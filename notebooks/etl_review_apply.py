"""The runs apply the decisions the review queue page wrote (#789).

One planner per queue, each pure: `plan_fuzzy`, `plan_fantrax`, `plan_dynasty`. A planner takes the whole review table,
the stored `app.review_decision` and the tables it checks against, and returns
what to write and which review rows to stamp (`etl_helpers.Applied`). The
transaction is `etl_helpers.apply_review`: the open rows are locked FOR UPDATE
before the decisions are read, so a decision withdrawn before that is not
applied and one withdrawn after it is refused by the database.

A live decision applies only to the open row its `row_created_at` names. A
decision the checks refuse leaves its row open: the reason is in the run log and
in the count, never on the row (the review tables have no column for it).
`not_sure` applies nothing and leaves its row open. A withdrawn decision is
never read as live. Nothing here signs in or reads a file.

Stamps: `resolved_at` is the run's time, `resolution` is `applied:` and the
decision.
"""
import json
import re

import pandas as pd

import etl_helpers as etl

FUZZY = "review_fuzzy_matches"
FANTRAX = "review_fantrax_crosswalk"
DYNASTY = "review_dynasty_crosswalk"
FUZZY_KEY = ["new_name", "source"]
FANTRAX_KEY = ["scorer_id"]
DYNASTY_KEY = ["source_uid"]
APPLIED = "applied:"
GSIS_SHAPE = re.compile(r"[0-9A-Za-z-]{1,24}")
OVERRIDE_COLUMNS = ["scorer_id", "gsis_id", "note", "recorded_at", "origin"]
OVERRIDE_ORIGIN = "apply_script"

FUZZY_READS = {"dim_rookie_prospect": None, "dim_position": None, "dim_school": None,
               "dim_player_alias": ["name_clean", "position_raw"]}
FANTRAX_READS = {"dim_fantrax_crosswalk": ["scorer_id", "gsis_id"], "dim_nfl_players": ["gsis_id"],
                 "dim_fantrax_crosswalk_override": ["scorer_id", "gsis_id"], etl.GSIS_LINK_TABLE: None}
DYNASTY_READS = {"dim_dynasty_crosswalk": None, "dim_nfl_players": ["gsis_id"], etl.GSIS_LINK_TABLE: None}


def blank_report() -> dict:
    return {"applied": 0, "refused": [], "not_sure": 0, "closed": 0}


def _text(value) -> str:
    return "" if pd.isna(value) else str(value).strip()


def _pairs(name: str, key: list[str], rows: pd.DataFrame, live: pd.DataFrame | None, report: dict):
    """The open rows of `rows` with the live decision each one has, as
    `[(row, decision or None)]`. A live decision on a row that is not open
    counts in `report["closed"]` unless the row was closed by applying it."""
    decided = {}
    if live is not None and len(live):
        mine = live[(live["review_table"] == name) & ~live["withdrawn"].astype(bool)]
        for d in mine.to_dict("records"):
            ids = json.loads(d["row_key"])
            decided[tuple(str(ids.get(k)) for k in key) + (d["row_created_at"],)] = d
    pairs = []
    for row in rows.to_dict("records"):
        stamp = tuple(str(row[k]) for k in key) + (row["created_at"],)
        d = decided.get(stamp)
        if pd.isna(row["resolved_at"]):
            pairs.append((row, d))
        elif d is not None and not _text(row["resolution"]).startswith(APPLIED):
            report["closed"] += 1
    return pairs


def _refuse(report: dict, row: dict, key: list[str], why: str) -> None:
    report["refused"].append(("|".join(_text(row[k]) for k in key), why))


def _stamp(row: dict, decision: str, when) -> dict:
    return {**row, "resolved_at": when, "resolution": APPLIED + decision}


def _stamps(rows: list[dict], name: str) -> pd.DataFrame:
    columns = [c["name"] for c in etl._table_entry(name)["columns"]]
    return pd.DataFrame(rows, columns=columns) if rows else etl.empty_frame(etl._table_entry(name))


def plan_fuzzy(rows, live, stored, now) -> etl.Applied:
    """03z's two decisions, from the page: `same_player` links the row's name
    to its best match, `another_candidate` to the chosen `player_key` (which
    must be a stored prospect), `new_player` adds a prospect. Each is recorded
    in `dim_player_alias` so the matcher never asks again."""
    report = blank_report()
    prospects = stored["dim_rookie_prospect"]
    known = set(prospects["player_key"])
    pos_map, sch_map = stored["dim_position"], stored["dim_school"]
    new_rows, aliases, stamped = [], [], []
    for row, d in _pairs(FUZZY, FUZZY_KEY, rows, live, report):
        if d is None:
            continue
        kind = d["decision"]
        if kind == "not_sure":
            report["not_sure"] += 1
            continue
        pos = _text(row["new_position"]).upper()
        school = _text(row["new_school"])
        name = _text(row["new_name"])
        if kind == "new_player":
            pkey = etl.generate_player_key(name, pos, school)
            if pkey not in known:
                p = pos_map[pos_map["position_raw"] == pos]
                s = sch_map[sch_map["school_raw"] == school]
                new_rows.append({
                    "player_key": pkey, "player_name": name,
                    "player_name_clean": etl.clean_player_name(name),
                    "position_raw": pos,
                    "position_detail": p["position_detail"].iloc[0] if len(p) else None,
                    "position_group": p["position_group"].iloc[0] if len(p) else None,
                    "side_of_ball": p["side_of_ball"].iloc[0] if len(p) else None,
                    "fantasy_relevant": p["fantasy_relevant"].iloc[0] if len(p) else False,
                    "school_raw": school,
                    "school_canonical": s["school_canonical"].iloc[0] if len(s) else school,
                    "conference": s["conference"].iloc[0] if len(s) else "Unknown",
                    "height_inches": None, "weight": None, "pfr_id": None, "cfb_id": None,
                    "gsis_id": pd.NA, "draft_year": etl.CFG.draft_year,
                    "source": _text(row["source"]) or "review", "added_date": etl.TODAY})
                known.add(pkey)
            alias_decision = "new"
        else:
            pkey = _text(row["best_match_key"]) if kind == "same_player" else _text(d["chosen_player_key"])
            if not pkey:
                _refuse(report, row, FUZZY_KEY, "no player_key to link to")
                continue
            if kind == "another_candidate" and pkey not in known:
                _refuse(report, row, FUZZY_KEY, "the chosen player_key is not in dim_rookie_prospect")
                continue
            alias_decision = "match"
        clean = _text(row["new_name_clean"]) or etl.clean_player_name(name)
        aliases.append({"name_clean": clean, "position_raw": pos, "player_key": pkey,
                        "decision": alias_decision, "source_example": _text(row["source"]),
                        "decided_date": etl.TODAY})
        stamped.append(_stamp(row, kind, now))
        report["applied"] += 1
    writes = []
    if new_rows:
        entry = etl._table_entry("dim_rookie_prospect")
        columns = [c["name"] for c in entry["columns"]]
        writes.append((entry, pd.DataFrame(new_rows).reindex(columns=columns), "upsert", None))
    if aliases:
        writes.append((etl._table_entry("dim_player_alias"),
                       pd.DataFrame(aliases).drop_duplicates(["name_clean", "position_raw"], keep="last"),
                       "upsert", None))
    return etl.Applied(writes, _stamps(stamped, FUZZY), report)


def plan_fantrax(rows, live, stored, now) -> etl.Applied:
    """A Fantrax decision becomes one row of `dim_fantrax_crosswalk_override`,
    which 04z reads first: `same_player` the row's guess, `another_candidate`
    the chosen `gsis_id`, `new_player` "new". The checks are the Record a
    crosswalk override workflow's, `etl.crosswalk_override_problems`, run for
    each decision in turn over the overrides the earlier ones added, so two
    decisions cannot claim one id, and an existing override is never replaced."""
    report = blank_report()
    crosswalk, players = stored["dim_fantrax_crosswalk"], stored["dim_nfl_players"]
    if crosswalk is None or players is None:
        missing = [t for t, f in (("dim_fantrax_crosswalk", crosswalk), ("dim_nfl_players", players)) if f is None]
        raise etl.TableNotFound(f"{', '.join(missing)}: no data")
    overrides = stored["dim_fantrax_crosswalk_override"]
    if overrides is None:
        overrides = pd.DataFrame({"scorer_id": pd.Series(dtype=str), "gsis_id": pd.Series(dtype=str)})
    links = stored[etl.GSIS_LINK_TABLE]
    added, stamped = [], []
    for row, d in _pairs(FANTRAX, FANTRAX_KEY, rows, live, report):
        if d is None:
            continue
        kind = d["decision"]
        if kind == "not_sure":
            report["not_sure"] += 1
            continue
        if kind == "new_player":
            target = etl.OVERRIDE_NEW
        elif kind == "same_player":
            target = _text(row["gsis_id"])
        else:
            target = _text(d["chosen_gsis_id"])
        if not target:
            _refuse(report, row, FANTRAX_KEY, "no gsis_id to record")
            continue
        if target != etl.OVERRIDE_NEW and not GSIS_SHAPE.fullmatch(target):
            _refuse(report, row, FANTRAX_KEY, "the gsis_id is not shaped like a registry id")
            continue
        sid = _text(row["scorer_id"])
        problems = etl.crosswalk_override_problems(sid, target, False, crosswalk, players, overrides, links)
        if problems:
            _refuse(report, row, FANTRAX_KEY, "; ".join(problems))
            continue
        added.append({"scorer_id": sid, "gsis_id": target, "note": f"review decision {d['decision_id']}",
                      "recorded_at": now.floor("us"), "origin": OVERRIDE_ORIGIN})
        overrides = pd.concat([overrides, pd.DataFrame([{"scorer_id": sid, "gsis_id": target}])],
                              ignore_index=True)
        stamped.append(_stamp(row, kind, now))
        report["applied"] += 1
    writes = [(etl._table_entry("dim_fantrax_crosswalk_override"),
               pd.DataFrame(added, columns=OVERRIDE_COLUMNS), "upsert", None)] if added else []
    return etl.Applied(writes, _stamps(stamped, FANTRAX), report)


def plan_dynasty(rows, live, stored, now) -> etl.Applied:
    """A dynasty decision is kept on the player's own row of
    `dim_dynasty_crosswalk`, marked `manual` (`new` for a player in no registry),
    and 04h and 04x read those rows first (`etl.stored_manual_overrides`), so the
    next rebuild keeps it. A review row carries no guess id (the resolver leaves
    `gsis_id` empty for `review` and `unmatched`), so `same_player` has nothing to
    record and is refused; `another_candidate` records the chosen `gsis_id`
    (a `chosen_player_key` alone is refused: this table is keyed on gsis_id).
    The id must be in `dim_nfl_players` (as its newest id, `etl.current_gsis`)
    and no other source_uid of the same source may hold it; the decisions of one
    run claim ids in turn."""
    report = blank_report()
    crosswalk, players = stored["dim_dynasty_crosswalk"], stored["dim_nfl_players"]
    if crosswalk is None or players is None:
        missing = [t for t, f in (("dim_dynasty_crosswalk", crosswalk), ("dim_nfl_players", players)) if f is None]
        raise etl.TableNotFound(f"{', '.join(missing)}: no data")
    links = stored[etl.GSIS_LINK_TABLE]
    registry = set(players["gsis_id"])
    known = registry | (set(links["old_gsis_id"]) if links is not None else set())
    held = {}
    for r in crosswalk.itertuples(index=False):
        if not pd.isna(r.gsis_id):
            held[r.source_uid] = (r.source, r.gsis_id)
    columns = [c["name"] for c in etl._table_entry("dim_dynasty_crosswalk")["columns"]]
    written, stamped = [], []
    for row, d in _pairs(DYNASTY, DYNASTY_KEY, rows, live, report):
        if d is None:
            continue
        kind = d["decision"]
        if kind == "not_sure":
            report["not_sure"] += 1
            continue
        uid, source = _text(row["source_uid"]), _text(row["source"])
        if kind == "new_player":
            gsis, method = None, "new"
        elif kind == "same_player":
            _refuse(report, row, DYNASTY_KEY, "no gsis_id to record: the row has no guess, choose a candidate")
            continue
        else:
            target = _text(d["chosen_gsis_id"])
            if not target:
                _refuse(report, row, DYNASTY_KEY, "no gsis_id to record")
                continue
            if not GSIS_SHAPE.fullmatch(target):
                _refuse(report, row, DYNASTY_KEY, "the gsis_id is not shaped like a registry id")
                continue
            if target not in known:
                _refuse(report, row, DYNASTY_KEY, f"gsis_id {target} is not in dim_nfl_players")
                continue
            gsis = etl.current_gsis(pd.Series([target]), links).iat[0]
            if gsis not in registry:
                _refuse(report, row, DYNASTY_KEY, f"gsis_id {target} (now {gsis}) is not in dim_nfl_players")
                continue
            rivals = sorted(u for u, (s, g) in held.items() if s == source and u != uid
                            and etl.current_gsis(pd.Series([g]), links).iat[0] == gsis)
            if rivals:
                _refuse(report, row, DYNASTY_KEY,
                        f"gsis_id {target} is already held by source_uid {rivals[0]} in dim_dynasty_crosswalk")
                continue
            method = "manual"
        if gsis is None:
            held.pop(uid, None)
        else:
            held[uid] = (source, gsis)
        written.append({**{c: row.get(c) for c in columns}, "gsis_id": gsis, "match_method": method,
                        "match_score": 100, "resolved_date": etl.TODAY})
        stamped.append(_stamp(row, kind, now))
        report["applied"] += 1
    writes = [(etl._table_entry("dim_dynasty_crosswalk"), pd.DataFrame(written, columns=columns),
               "upsert", None)] if written else []
    return etl.Applied(writes, _stamps(stamped, DYNASTY), report)


def report_lines(name: str, report: dict) -> list[str]:
    """The run log's lines for one queue: the counts, then each refusal with
    its reason. The first line is the one the run's digest keeps."""
    refused = len(report["refused"])
    where = " (reasons in the step's log)" if refused else ""
    lines = [f"[review-apply] {name}: applied {report['applied']}, refused {refused}{where}, "
             f"not sure {report['not_sure']}, decision on a closed row {report['closed']}"]
    lines += [f"[review-apply]   refused {key}: {why}" for key, why in report["refused"]]
    return lines


def run(name: str, planner, reads, *, decisions=None, now=None, out=print) -> dict | None:
    """One queue's apply step: applies its decisions and prints the counts.
    With no database (ETL_STORAGE is not postgres) and no `decisions` it says so
    and applies nothing, returning None, as 02l does."""
    if decisions is None and not etl.source_available():
        out(f"[review-apply] {name}: ETL_STORAGE is not postgres; the decisions are in the database "
            f"only, nothing applied")
        return None
    made = etl.apply_review(name, planner, reads, decisions=decisions, now=now)
    for line in report_lines(name, made.report):
        out(line)
    return made.report


def main(apply) -> int:
    """An apply step's exit: 0 when it ran or had no database, 1 on an error,
    named by its type and first line only (a message may hold a value)."""
    try:
        apply()
        return 0
    except etl.StorageError as exc:
        print(f"FAILED: {type(exc).__name__}: {(str(exc).splitlines() or [''])[0]}")
        return 1
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__} (no detail printed: it may hold a value)")
        return 1


def apply_fuzzy(**kw) -> dict | None:
    return run(FUZZY, plan_fuzzy, FUZZY_READS, **kw)


def apply_fantrax(**kw) -> dict | None:
    return run(FANTRAX, plan_fantrax, FANTRAX_READS, **kw)


def apply_dynasty(**kw) -> dict | None:
    return run(DYNASTY, plan_dynasty, DYNASTY_READS, **kw)
