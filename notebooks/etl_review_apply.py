"""The runs apply the decisions the review queue page wrote (#789).

One planner per queue, each pure: `plan_fuzzy`, `plan_fantrax`, `plan_dynasty`. A planner takes the whole review table,
the stored `app.review_decision` and the tables it checks against, and returns
what to write and which review rows to stamp (`etl_helpers.Applied`). The
transaction is `etl_helpers.apply_review`: the open rows are locked FOR UPDATE
before the decisions are read, so a decision withdrawn before that is not
applied and one withdrawn after it is refused by the database.

A live decision applies only to the open row its `row_created_at` names. A
decision the checks refuse leaves its row open: its reason is a fixed sentence
(the REASON_* constants and the kinds of `etl.crosswalk_override_issues`), and
the run log, which is public, holds each reason with how many decisions it
stopped and no value of a row: no key, name, source id or gsis_id. Which row it
is, a person sees on the review page, where it stays open.
`not_sure` applies nothing and leaves its row open. A withdrawn decision is
never read as live. Nothing here signs in or reads a file.

Stamps: `resolved_at` is the run's time, `resolution` is `applied:` and the
decision.

The reason of a refusal stays on its row (#1106): in `resolution` of the row
that stays open, as `refused:<decision_id>:<code>`, with `resolved_at` empty, so
every reader that asks `resolved_at` still counts the row as open. The code is a
short fixed word from `REFUSAL_CODES`, never a value of a row. The decision's id
is in it so the page shows a reason only beside the decision it belongs to. An
open row that holds a mark and whose decision was withdrawn, is `not_sure` or is
not refused now has the mark cleared; a row whose mark is right already is not
written again. The filing of the queue (`etl._queue_batch`) keeps the mark of a
row it raises again with the same guess.

A decision stamped `applied:` whose write is not in its target table any more
(a held Chain reloaded the table from the snapshot, a step failed past its
commit, a run never published) is applied again by the same planner in the next
step (F1 of #1036). Each planner says when a write is lost; the bounds: only
the newest applied decision of a target key counts, a key with an open row is
left alone (in the rookie queue a `new_player` is not, when an open row of the
key has a live `new_player`: both are worked and the school rule picks one), the
checks run again and a refusal opens the row, and the count line
says how many were applied again. The database refuses to withdraw a decision
whose row is stamped, so no lock is added.
"""
import json
import re
from collections import Counter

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
REASON_NO_KEY = "no player_key to link to"
REASON_NOT_PROSPECT = "the chosen player_key is not in dim_rookie_prospect"
REASON_GUESS_GONE = "the best match is not in dim_rookie_prospect"
REASON_NAME_TAKEN = "the clean name is a prospect already: choose that player"
REASON_CONFLICT = "two decisions of this run give one clean name two different players"
REASON_NO_GSIS = "no gsis_id to record"
REASON_NO_GUESS = "no gsis_id to record: the row has no guess, choose a candidate"
REASON_SHAPE = "the gsis_id is not shaped like a registry id"
REASON_NOT_REGISTRY = "the gsis_id is not in dim_nfl_players"
REASON_NOT_NEWEST = "the newest id of the gsis_id is not in dim_nfl_players"
REASON_HELD = "the gsis_id is already held by another source_uid of the source in dim_dynasty_crosswalk"
OVERRIDE_ORIGIN = "apply_script"
UNDECIDED = ("review", "unmatched")
REFUSED = etl.REFUSED_MARK
OTHER_CODE = "other"
# The code of each reason a planner can give, #1106: the REASON_* constants and the kinds
# `etl.crosswalk_override_issues` returns (written as their sentences, since that function keeps
# them inline). The page has its own words for each code. A reason with no entry is stored as
# OTHER_CODE, and tests/test_review_apply.py fails until it has one.
REFUSAL_CODES = {
    REASON_NO_KEY: "no_key",
    REASON_NOT_PROSPECT: "not_prospect",
    REASON_GUESS_GONE: "guess_gone",
    REASON_NAME_TAKEN: "name_taken",
    REASON_CONFLICT: "conflict",
    REASON_NO_GSIS: "no_gsis",
    REASON_NO_GUESS: "no_guess",
    REASON_SHAPE: "bad_shape",
    REASON_NOT_REGISTRY: "not_registry",
    REASON_NOT_NEWEST: "not_newest",
    REASON_HELD: "id_held",
    "the scorer_id is not in dim_fantrax_crosswalk": "scorer_unknown",
    "the gsis_id is not in dim_nfl_players and is not new": "gsis_unknown",
    "the gsis_id is already claimed by another scorer_id in dim_fantrax_crosswalk": "gsis_claimed_crosswalk",
    "the gsis_id is already claimed by another scorer_id in dim_fantrax_crosswalk_override": "gsis_claimed_override",
    "the scorer_id already has an override": "override_exists",
}

FUZZY_READS = {"dim_rookie_prospect": None, "dim_position": None, "dim_school": None,
               "dim_player_alias": ["name_clean", "position_raw", "player_key"]}
FANTRAX_READS = {"dim_fantrax_crosswalk": ["scorer_id", "gsis_id"], "dim_nfl_players": ["gsis_id"],
                 "dim_fantrax_crosswalk_override": ["scorer_id", "gsis_id"], etl.GSIS_LINK_TABLE: None}
RANKINGS = "fact_dynasty_ranking_metrics"
DYNASTY_READS = {"dim_dynasty_crosswalk": None, "dim_nfl_players": ["gsis_id"], etl.GSIS_LINK_TABLE: None,
                 RANKINGS: None}


def blank_report() -> dict:
    return {"applied": 0, "refused": [], "not_sure": 0, "closed": 0, "again": 0, "_marked": []}


def _text(value) -> str:
    return "" if pd.isna(value) else str(value).strip()


def _pairs(name: str, key: list[str], rows: pd.DataFrame, live: pd.DataFrame | None, report: dict,
           target=None, lost=None, new_joins_open=False):
    """The rows to work, each with the live decision it has, as
    `[(row, decision or None, again)]`: the open rows (`again` False), then,
    when `lost` is given, the rows stamped `applied:` whose write is lost
    (`again` True: they are applied again, F1 of #1036).

    A live decision on a row that is not open counts in `report["closed"]`
    unless the row was closed by applying it. Of the applied rows, bound 1: only
    the newest applied decision of a target key (`target(row)`, by `resolved_at`;
    a tie is all of them) is looked at; bound 2: a target key that has an open
    row is left alone, the person is asked again on the page. `lost(row,
    decision, older)` says whether the write of that decision is missing from
    the stored target table, `older` being the earlier applied
    `[(row, decision)]` of the same target key. With `new_joins_open` (the
    rookie queue) bound 2 has one exception: an applied `new_player` goes
    through `lost` too when an open row of its key has a live `new_player`."""
    decided = {}
    if live is not None and len(live):
        mine = live[(live["review_table"] == name) & ~live["withdrawn"].astype(bool)]
        for d in mine.to_dict("records"):
            ids = json.loads(d["row_key"])
            decided[tuple(str(ids.get(k)) for k in key) + (d["row_created_at"],)] = d
    pairs, applied, open_targets = [], {}, {}
    for row in rows.to_dict("records"):
        stamp = tuple(str(row[k]) for k in key) + (row["created_at"],)
        d = decided.get(stamp)
        if pd.isna(row["resolved_at"]):
            pairs.append((row, d, False))
            if lost is not None:
                open_targets.setdefault(target(row), []).append(d)
        elif d is not None and not _text(row["resolution"]).startswith(APPLIED):
            report["closed"] += 1
        elif d is not None and lost is not None:
            applied.setdefault(target(row), []).append((row, d))
    for t, group in applied.items():
        newest = max(r["resolved_at"] for r, _ in group)
        older = [(r, d) for r, d in group if r["resolved_at"] < newest]
        for r, d in group:
            if t in open_targets and not (new_joins_open and d["decision"] == "new_player" and any(
                    o is not None and o["decision"] == "new_player" for o in open_targets[t])):
                continue
            if r["resolved_at"] == newest and d["decision"] != "not_sure" and lost(r, d, older):
                pairs.append((r, d, True))
    return pairs


def _code(why: str) -> str:
    return REFUSAL_CODES.get(why, OTHER_CODE)


def _refuse(report: dict, why: str, row: dict, d: dict, again: bool = False, code: str | None = None) -> None:
    """Count a refusal of the decision `d` on `row`, and take its mark for the
    row (`_finish`): `refused:<decision_id>:<code>`, the code of `why` (`why` may
    join several kinds: the caller gives the first one's code). A decision that
    was applied before (`again`, the row is stamped) is refused now: its row is
    opened again with the mark, so the person is asked on the page and no stamp
    says it is done."""
    report["refused"].append(why)
    report["_marked"].append((row, f"{REFUSED}{d['decision_id']}:{code or _code(why)}", again))


def _identity(row: dict, key: list[str]) -> tuple:
    return tuple(str(row[k]) for k in key) + (str(row["created_at"]),)


def _finish(rows: pd.DataFrame, key: list[str], report: dict, stamped: list[dict]) -> None:
    """Add to `stamped` the writes the marks need (#1106): a row applied before and
    refused now, opened again with its mark; of the open rows that no stamp
    touches, one this run refused takes its mark unless it holds that mark
    already, and one that holds a mark and was not refused now has it cleared
    (the decision was withdrawn or is `not_sure`, or the row has none). A row
    that is right is not written."""
    wanted = {}
    for row, mark, again in report.pop("_marked"):
        if again:
            stamped.append({**row, "resolved_at": pd.NaT, "resolution": mark})
        else:
            wanted[_identity(row, key)] = mark
    done = {_identity(r, key) for r in stamped}
    for row in rows.to_dict("records"):
        who = _identity(row, key)
        if not pd.isna(row["resolved_at"]) or who in done:
            continue
        have, want = _text(row["resolution"]), wanted.get(who)
        if want is None and have.startswith(REFUSED):
            stamped.append({**row, "resolution": None})
        elif want is not None and want != have:
            stamped.append({**row, "resolution": want})


def _stamp(row: dict, decision: str, when) -> dict:
    return {**row, "resolved_at": when, "resolution": APPLIED + decision}


def _stamps(rows: list[dict], name: str) -> pd.DataFrame:
    columns = [c["name"] for c in etl._table_entry(name)["columns"]]
    if not rows:
        return etl.empty_frame(etl._table_entry(name))
    frame = pd.DataFrame(rows, columns=columns)
    frame["resolved_at"] = pd.to_datetime(frame["resolved_at"], utc=True).astype("datetime64[us, UTC]")
    return frame


def _fuzzy_target(row: dict) -> tuple:
    """The alias a fuzzy row's decision writes: its clean name and position."""
    name = _text(row["new_name"])
    return (_text(row["new_name_clean"]) or etl.clean_player_name(name), _text(row["new_position"]).upper())


def _fuzzy_pkey(row: dict, d: dict) -> str:
    """The `player_key` a fuzzy decision points the alias at, before any check."""
    kind = d["decision"]
    if kind == "new_player":
        return etl.generate_player_key(_text(row["new_name"]), _text(row["new_position"]).upper(),
                                       _text(row["new_school"]))
    return _text(row["best_match_key"]) if kind == "same_player" else _text(d["chosen_player_key"])


def _clean_of(row: dict) -> str:
    return _text(row["new_name_clean"]) or etl.clean_player_name(_text(row["new_name"]))


def _new_player_anchors(rows: pd.DataFrame, known: set) -> dict:
    """The prospect an earlier run made for a clean name and school (#1079):
    `{(clean name, school in lower case): player_key}`, from the rows stamped
    `applied:new_player` with a school whose own generated key is a stored
    prospect, the earliest row (`created_at`, then `source`) first. A page lists
    one player under two positions and the position is in the key: the row of
    the other position joins this prospect and is not taken for a second one."""
    done = rows[rows["resolution"].fillna("").astype(str).eq(APPLIED + "new_player")]
    out: dict = {}
    for row in done.sort_values(["created_at", "source"]).to_dict("records"):
        school = _text(row["new_school"])
        if not school:
            continue
        pkey = etl.generate_player_key(_text(row["new_name"]), _text(row["new_position"]).upper(), school)
        if pkey in known:
            out.setdefault((_clean_of(row), school.lower()), pkey)
    return out


def _one_player_of_one_school(group: list, known: set) -> None:
    """One clean name, every decision `new_player`, and the rows that name a
    school name one: they are one player (#1079). The first by `created_at`,
    then `source`, makes the prospect (a prospect that is stored already is
    the one); every other row's `player_key` is that one, and the row only writes
    its own position's alias (`follows`). Two schools, a decision of another kind
    or a row with no school leave the group as it is."""
    if not all(c["kind"] == "new_player" for c in group):
        return
    schooled = [c for c in group if c["school"]]
    if len({c["school"].lower() for c in schooled}) != 1 or len({c["pkey"] for c in schooled}) == 1:
        return

    def order(c):
        return (c["row"]["created_at"], _text(c["row"]["source"]))

    stored_ones = [c for c in schooled if c["pkey"] in known]
    lead = min(stored_ones or schooled, key=order)
    for c in schooled:
        c["pkey"] = lead["pkey"]
        c["follows"] = c is not lead and lead["pkey"] not in known


def plan_fuzzy(rows, live, stored, now) -> etl.Applied:
    """03z's two decisions, from the page: `same_player` links the row's name
    to its best match, `another_candidate` to the chosen `player_key` (which
    must be a stored prospect), `new_player` adds a prospect. Each is recorded
    in `dim_player_alias` so the matcher never asks again.

    A write is lost (F1 of #1036) when `dim_player_alias` has no row for the
    clean name and position, or that row points where an older applied decision
    of the same name and position pointed. An alias that points anywhere else is
    not lost, and a prospect that is missing while his alias stands was removed
    by `01a`, so he stays removed: a `new_player` row whose alias points at a key
    that is no prospect any more is not lost, whichever older decision wrote that
    key (#1045). A `new_player` applied again whose own
    `player_key` is still a prospect writes only his alias. The alias is compared
    with the key the row writes: for a `new_player` row that joined another one
    (`_new_player_anchors`) the key of the prospect it joined (#1093).

    A page lists a player at more than one position, so one clean name can be on
    the review page once per position (#1079). `new_player` rows of one clean name
    that name one school add one prospect (the first row by `created_at`, then
    `source`), and each other row writes only the alias of its own position to
    that `player_key`; so does an open row whose name and school an earlier run
    added. A prospect's `draft_year` is the class of the row's source
    (`etl.rookie_class_year`)."""
    report = blank_report()
    prospects = stored["dim_rookie_prospect"]
    known = set(prospects["player_key"])
    taken = set(prospects["player_name_clean"].where(prospects["player_name_clean"].notna(),
                                                     prospects["player_name"].map(etl.clean_player_name)))
    pos_map, sch_map = stored["dim_position"], stored["dim_school"]
    held_aliases = stored["dim_player_alias"]
    points = {} if held_aliases is None else {
        (_text(n), _text(p)): _text(k) for n, p, k in
        zip(held_aliases["name_clean"], held_aliases["position_raw"], held_aliases["player_key"])}

    anchors = _new_player_anchors(rows, known)

    def written(row, d) -> str:
        own = _fuzzy_pkey(row, d)
        school = _text(row["new_school"])
        if d["decision"] == "new_player" and school:
            return anchors.get((_clean_of(row), school.lower()), own)
        return own

    def lost(row, d, older) -> bool:
        have = points.get(_fuzzy_target(row))
        if have is None:
            return True
        if d["decision"] == "new_player" and have not in known:
            return False
        return have != written(row, d) and have in {written(r, o) for r, o in older}

    cands = []
    for row, d, again in _pairs(FUZZY, FUZZY_KEY, rows, live, report, _fuzzy_target, lost, True):
        if d is None:
            continue
        kind = d["decision"]
        if kind == "not_sure":
            report["not_sure"] += 1
            continue
        pos = _text(row["new_position"]).upper()
        school = _text(row["new_school"])
        name = _text(row["new_name"])
        clean = _clean_of(row)
        if kind == "new_player":
            pkey = etl.generate_player_key(name, pos, school)
            anchor = anchors.get((clean, school.lower())) if school else None
            if anchor and anchor != pkey:
                pkey = anchor
            elif not (again and pkey in known) and (pkey in known or clean in taken):
                _refuse(report, REASON_NAME_TAKEN, row, d, again)
                continue
            alias_decision = "new"
        else:
            pkey = _text(row["best_match_key"]) if kind == "same_player" else _text(d["chosen_player_key"])
            if not pkey:
                _refuse(report, REASON_NO_KEY, row, d, again)
                continue
            if pkey not in known:
                _refuse(report, REASON_NOT_PROSPECT if kind == "another_candidate" else REASON_GUESS_GONE,
                        row, d, again)
                continue
            alias_decision = "match"
        cands.append({"row": row, "d": d, "kind": kind, "pkey": pkey, "clean": clean, "pos": pos, "school": school,
                      "name": name, "alias": alias_decision, "again": again})
    by_name: dict = {}
    for c in cands:
        by_name.setdefault(c["clean"], []).append(c)
    dropped = set()
    for group in by_name.values():
        _one_player_of_one_school(group, known)
        if len({c["pkey"] for c in group}) == 1:
            continue
        schooled = {c["pkey"] for c in group if c["kind"] == "new_player" and c["school"]}
        if all(c["kind"] == "new_player" for c in group) and len(schooled) == 1:
            made = next(iter(schooled))
            why = REASON_NAME_TAKEN
        else:
            made, why = None, REASON_CONFLICT
        for c in group:
            if c["pkey"] != made:
                dropped.add(id(c))
                _refuse(report, why, c["row"], c["d"], c["again"])
    new_rows, aliases, stamped = [], [], []
    for c in cands:
        if id(c) in dropped:
            continue
        row, pkey, pos, school, name = c["row"], c["pkey"], c["pos"], c["school"], c["name"]
        if c["kind"] == "new_player" and pkey not in known and not c.get("follows"):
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
                "gsis_id": pd.NA, "draft_year": etl.rookie_class_year(_text(row["source"])),
                "source": _text(row["source"]) or "review", "added_date": etl.TODAY})
            known.add(pkey)
        aliases.append({"name_clean": c["clean"], "position_raw": pos, "player_key": pkey,
                        "decision": c["alias"], "source_example": _text(row["source"]),
                        "decided_date": etl.TODAY})
        stamped.append(_stamp(row, c["kind"], now))
        report["applied"] += 1
        report["again"] += c["again"]
    _finish(rows, FUZZY_KEY, report, stamped)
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
    decisions cannot claim one id, and an existing override is never replaced.

    A write is lost (F1 of #1036) when `dim_fantrax_crosswalk_override` has no
    row for the `scorer_id`."""
    report = blank_report()
    crosswalk, players = stored["dim_fantrax_crosswalk"], stored["dim_nfl_players"]
    if crosswalk is None or players is None:
        missing = [t for t, f in (("dim_fantrax_crosswalk", crosswalk), ("dim_nfl_players", players)) if f is None]
        raise etl.TableNotFound(f"{', '.join(missing)}: no data")
    overrides = stored["dim_fantrax_crosswalk_override"]
    if overrides is None:
        overrides = pd.DataFrame({"scorer_id": pd.Series(dtype=str), "gsis_id": pd.Series(dtype=str)})
    links = stored[etl.GSIS_LINK_TABLE]
    recorded = set(overrides["scorer_id"])
    added, stamped = [], []

    def scorer(row) -> tuple:
        return (_text(row["scorer_id"]),)

    for row, d, again in _pairs(FANTRAX, FANTRAX_KEY, rows, live, report, scorer,
                                lambda row, decision, older: scorer(row)[0] not in recorded):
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
            _refuse(report, REASON_NO_GSIS, row, d, again)
            continue
        if target != etl.OVERRIDE_NEW and not GSIS_SHAPE.fullmatch(target):
            _refuse(report, REASON_SHAPE, row, d, again)
            continue
        sid = _text(row["scorer_id"])
        issues = etl.crosswalk_override_issues(sid, target, False, crosswalk, players, overrides, links)
        if issues:
            _refuse(report, "; ".join(dict.fromkeys(why for why, _ in issues)), row, d, again, _code(issues[0][0]))
            continue
        added.append({"scorer_id": sid, "gsis_id": target, "note": f"review decision {d['decision_id']}",
                      "recorded_at": now.floor("us"), "origin": OVERRIDE_ORIGIN})
        overrides = pd.concat([overrides, pd.DataFrame([{"scorer_id": sid, "gsis_id": target}])],
                              ignore_index=True)
        stamped.append(_stamp(row, kind, now))
        report["applied"] += 1
        report["again"] += again
    _finish(rows, FANTRAX_KEY, report, stamped)
    writes = [(etl._table_entry("dim_fantrax_crosswalk_override"),
               pd.DataFrame(added, columns=OVERRIDE_COLUMNS), "upsert", None)] if added else []
    return etl.Applied(writes, _stamps(stamped, FANTRAX), report)


def _ranking_fixes(ranking, ids: dict) -> pd.DataFrame | None:
    """The rows of `fact_dynasty_ranking_metrics` that take an id (#1040), as the
    stored rows with only `gsis_id` set: of each source's newest `snapshot_date`
    only, the rows of a `(source_name, source_player_id)` in `ids` whose id is
    not None and whose `gsis_id` is empty. A row that holds an id is never
    changed, and nothing else on it. None when no row changes."""
    if ranking is None or not len(ranking) or not any(g is not None for g in ids.values()):
        return None
    newest = ranking.groupby("source_name")["snapshot_date"].transform("max")
    wanted = [ids.get((_text(s), _text(p))) for s, p in zip(ranking["source_name"], ranking["source_player_id"])]
    hit = ((ranking["snapshot_date"] == newest) & ranking["gsis_id"].map(_text).eq("")
           & pd.Series([g is not None for g in wanted], index=ranking.index))
    if not hit.any():
        return None
    fixed = ranking[hit].copy()
    fixed["gsis_id"] = [g for g, h in zip(wanted, hit) if h]
    return fixed


def plan_dynasty(rows, live, stored, now) -> etl.Applied:
    """A dynasty decision is kept on the player's own row of
    `dim_dynasty_crosswalk`, marked `manual` (`new` for a player in no registry),
    and 04h reads those rows first (`etl.stored_manual_overrides`), so the
    next rebuild keeps it. A review row carries no guess id (the resolver leaves
    `gsis_id` empty for `review` and `unmatched`), so `same_player` has nothing to
    record and is refused; `another_candidate` records the chosen `gsis_id`
    (a `chosen_player_key` alone is refused: this table is keyed on gsis_id).
    The id must be in `dim_nfl_players` (as its newest id, `etl.current_gsis`)
    and no other source_uid of the same source may hold it; the decisions of one
    run claim ids in turn.

    The same transaction also sets that id on the rows already loaded in
    `fact_dynasty_ranking_metrics` (#1040), so the rankings know the player at the
    next daily run: the rows of the review row's `source` and `source_player_id`
    in that source's newest snapshot whose `gsis_id` is empty, and no other
    column. A `new_player`, a refused, a withdrawn and a `not_sure` decision
    correct nothing; older snapshots are left alone; a player not on the newest
    board has no row, and that is no error. `report["ranked"]` counts the rows.

    A write is lost (F1 of #1036) when the player's row in `dim_dynasty_crosswalk`
    is `review` or `unmatched` again, or is gone while its source still has other
    rows there. Any other method is not lost: a `new` that became an exact match,
    or an id a notebook's `MANUAL_OVERRIDES` replaced, stays as it is. The ranking
    rows are in the same Chain as that row, so a reload loses both and applying
    the decision again corrects both: no second rule of what is lost."""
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
    methods = dict(zip(crosswalk["source_uid"], crosswalk["match_method"]))
    sources = set(crosswalk["source"])
    written, stamped, ids = [], [], {}

    def lost(row, decision, older) -> bool:
        uid = _text(row["source_uid"])
        if uid in methods:
            return methods[uid] in UNDECIDED
        return _text(row["source"]) in sources

    for row, d, again in _pairs(DYNASTY, DYNASTY_KEY, rows, live, report,
                                lambda row: (_text(row["source_uid"]),), lost):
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
            _refuse(report, REASON_NO_GUESS, row, d, again)
            continue
        else:
            target = _text(d["chosen_gsis_id"])
            if not target:
                _refuse(report, REASON_NO_GSIS, row, d, again)
                continue
            if not GSIS_SHAPE.fullmatch(target):
                _refuse(report, REASON_SHAPE, row, d, again)
                continue
            if target not in known:
                _refuse(report, REASON_NOT_REGISTRY, row, d, again)
                continue
            gsis = etl.current_gsis(pd.Series([target]), links).iat[0]
            if gsis not in registry:
                _refuse(report, REASON_NOT_NEWEST, row, d, again)
                continue
            rivals = sorted(u for u, (s, g) in held.items() if s == source and u != uid
                            and etl.current_gsis(pd.Series([g]), links).iat[0] == gsis)
            if rivals:
                _refuse(report, REASON_HELD, row, d, again)
                continue
            method = "manual"
        if gsis is None:
            held.pop(uid, None)
        else:
            held[uid] = (source, gsis)
        written.append({**{c: row.get(c) for c in columns}, "gsis_id": gsis, "match_method": method,
                        "match_score": 100, "resolved_date": etl.TODAY})
        ids[(source, _text(row["source_player_id"]))] = gsis
        stamped.append(_stamp(row, kind, now))
        report["applied"] += 1
        report["again"] += again
    _finish(rows, DYNASTY_KEY, report, stamped)
    writes = [(etl._table_entry("dim_dynasty_crosswalk"), pd.DataFrame(written, columns=columns),
               "upsert", None)] if written else []
    fixed = _ranking_fixes(stored.get(RANKINGS), ids)
    report["ranked"] = 0 if fixed is None else len(fixed)
    if fixed is not None:
        writes.append((etl._table_entry(RANKINGS), fixed, "upsert", None))
    return etl.Applied(writes, _stamps(stamped, DYNASTY), report)


def report_lines(name: str, report: dict) -> list[str]:
    """The run log's lines for one queue: the counts, then one line for each
    kind of reason with how many decisions it stopped. A reason is a fixed
    sentence: no key, name, source id or gsis_id, since the log is public. The
    first line is the count line the run's digest reads; its number after
    `applied again` is how many of the applied decisions were applied again (F1
    of #1036). The dynasty queue's line ends with how many ranking rows it
    corrected (#1040)."""
    reasons = Counter(report["refused"])
    refused = len(report["refused"])
    where = " (reasons in the run log)" if refused else ""
    lines = [f"[review-apply] {name}: applied {report['applied']}, refused {refused}{where}, "
             f"not sure {report['not_sure']}, decision on a closed row {report['closed']}, "
             f"applied again {report.get('again', 0)}"]
    if "ranked" in report:
        lines[0] += f", ranking rows corrected {report['ranked']}"
    lines +=[f"[review-apply] {name}: {n} refused: {why}"
              for why, n in sorted(reasons.items(), key=lambda item: (-item[1], item[0]))]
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
