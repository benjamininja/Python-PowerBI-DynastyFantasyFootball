"""The `rankings` command — a format-scoped, per-position dynasty board.

Data grain reality (see the skill's data-model.md): a board is scoped to ONE
format, and the source defaults to the primary one available for that format.
DraftSharks' dynasty board holds offense (QB/RB/WR/TE) and IDP (DL/LB/DB) in
both SF and TEPP. A player stands on the board of the league's `position_group`,
in the order of DraftSharks' `ds_overall_rank`, numbered 1..N within the group
(ADR-0002). Only the dynasty `ds_` rows are read, so the redraft (`dsr_`) and
rest-of-season (`dsros_`) boards that share TEPP never reach a reply.

Layout/pagination and privacy delivery are shared (render.py / delivery.py); this
module is just the query + column mapping.
"""

from __future__ import annotations

import logging

import discord
import pandas as pd
from discord.ext import commands

import render
from config import Config
from delivery import CommandError, respond_with_embeds
from github_fetch import fetch_parquet

log = logging.getLogger("league-bot.rankings")

_METRICS_PATH = "data/fact_dynasty_ranking_metrics.parquet"
_PLAYERS_PATH = "data/dim_nfl_players.parquet"

# Each dynasty source folds its positional rank into the single EAV fact under a
# source-prefixed metric key (e.g. DynastySharks -> "ds_positional_rank").
_SOURCE_PREFIX = {"DynastySharks": "ds"}

# Display order. Grouping uses dim_nfl_players.position_group, which matches how
# each source ranks within positions: offense QB/RB/WR/TE, IDP DL/LB/DB. Grouping
# by the granular `position` instead fragments a source's single rank sequence
# across many fields with duplicate-looking #1s — verified against the data. Anything unlisted is appended by _order_positions.
_POSITION_ORDER = ["QB", "RB", "WR", "TE", "DL", "LB", "DB"]

# Preferred source per format when the user doesn't specify one.
_PREFERRED_SOURCE = {"SF": "DynastySharks", "TEPP": "DynastySharks"}

_DEFENSE = {"DL", "LB", "DB"}
_IDP_MESSAGE = "No IDP ranking source yet."

_DEFAULT_FORMAT = "SF"
_DEFENSE_FORMAT = "TEPP"
_DEFAULT_LIMIT = 10
_MAX_LIMIT = 25


def _order_positions(positions: list[str]) -> list[str]:
    known = [p for p in _POSITION_ORDER if p in positions]
    extra = sorted(p for p in positions if p not in _POSITION_ORDER)
    return known + extra


def _pick_source(df: pd.DataFrame, fmt: str, source: str | None) -> str:
    available = sorted(df["source_name"].unique())
    if not available:
        raise CommandError(f"No rankings found for **{fmt}** in the latest snapshot.")
    if source:
        if source not in available:
            raise CommandError(
                f"Source **{source}** has no **{fmt}** data. "
                f"Available for {fmt}: {', '.join(available)}."
            )
        return source
    preferred = _PREFERRED_SOURCE.get(fmt)
    if preferred and preferred in available:
        return preferred
    return available[0]


def _format_field(rows: pd.DataFrame) -> str:
    lines = [
        f"{render.fmt_int(r.positional_rank)}  {render.safe_str(r.player_name, 20):<20} "
        f"{render.safe_str(r.nfl_team, 3):<3}"
        for r in rows.itertuples()
    ]
    return render.mono_block(lines)


def _holds_defense(rank_rows: pd.DataFrame, players: pd.DataFrame) -> bool:
    if rank_rows.empty:
        return False
    latest = rank_rows[rank_rows["snapshot_date"] == rank_rows["snapshot_date"].max()]
    group = players.loc[players["gsis_id"].isin(latest["gsis_id"]), "position_group"]
    return bool(group.isin(_DEFENSE).any())


def build_rankings_embeds(
    cfg: Config,
    fmt: str | None = None,
    source: str | None = None,
    position: str | None = None,
    limit: int = _DEFAULT_LIMIT,
) -> list[discord.Embed]:
    asks_defense = bool(position) and position.upper() in _DEFENSE
    fmt = fmt.upper() if fmt else (_DEFENSE_FORMAT if asks_defense else _DEFAULT_FORMAT)
    limit = max(1, min(limit, _MAX_LIMIT))

    eav = fetch_parquet(_METRICS_PATH, cfg)
    players = fetch_parquet(_PLAYERS_PATH, cfg)

    formats = sorted(eav["format"].dropna().unique())
    if fmt not in formats:
        raise CommandError(f"Unknown format **{fmt}**. Available: {', '.join(formats)}.")

    # Pull just each source's positional-rank rows for this format — one row per
    # player per source — to say who is on the board. The order comes from the
    # source's overall-rank rows, read below.
    rank_keys = {f"{p}_positional_rank" for p in _SOURCE_PREFIX.values()}
    overall_keys = {f"{p}_overall_rank" for p in _SOURCE_PREFIX.values()}
    all_ranks = eav[eav["metric_key"].isin(rank_keys)]
    if asks_defense and not _holds_defense(all_ranks, players):
        raise CommandError(_IDP_MESSAGE)
    ranks = all_ranks[all_ranks["format"] == fmt]
    if ranks.empty:
        raise CommandError(f"No rankings found for **{fmt}** yet.")

    # Latest snapshot only — the fact is a manual-cadence time series.
    latest = ranks["snapshot_date"].max()
    ranks = ranks[ranks["snapshot_date"] == latest]

    src = _pick_source(ranks, fmt, source)
    ranks = ranks[ranks["source_name"] == src]

    # Identity (name / position group / team) lives on dim_nfl_players now — join
    # on gsis_id. Inner join drops any rank row whose gsis didn't resolve.
    if "gsis_id" not in ranks.columns:
        raise CommandError(
            f"Rankings for **{fmt}** are missing player identity — the dynasty "
            "pipeline likely needs its post-refactor re-run."
        )
    ident = players[["gsis_id", "display_name", "position_group", "team_abbr"]]
    board = ranks[["gsis_id"]].merge(ident, on="gsis_id", how="inner")

    overall = eav[
        eav["metric_key"].isin(overall_keys)
        & (eav["format"] == fmt)
        & (eav["snapshot_date"] == latest)
        & (eav["source_name"] == src)
    ][["gsis_id", "metric_num"]].rename(columns={"metric_num": "overall_rank"})
    board = board.merge(overall.drop_duplicates("gsis_id"), on="gsis_id", how="left")

    board = board.rename(
        columns={
            "display_name": "player_name",
            "team_abbr": "nfl_team",
            "position_group": "position",
        }
    )
    # Order by the source's overall rank, one list across positions; tie-break
    # (and a player with no overall row, last): player_name, then gsis_id.
    board = board.sort_values(
        ["overall_rank", "player_name", "gsis_id"], kind="stable"
    ).drop_duplicates("gsis_id")
    if board.empty:
        raise CommandError(f"No rankings to show for {fmt}/{src}.")

    # Number 1..N within each displayed group, in that order. The group is the
    # league's position_group, which can differ from the position the source
    # ranks a player in; the source's own positional rank is not shown, so two
    # rank lists that each start at 1 are never mixed (ADR-0002).
    board["positional_rank"] = board.groupby("position").cumcount() + 1

    if position:
        position = position.upper()
        if position not in set(board["position"]):
            avail = ", ".join(_order_positions(sorted(board["position"].dropna().unique())))
            raise CommandError(f"No **{position}** in {fmt}/{src}. Positions: {avail}.")
        positions = [position]
    else:
        positions = _order_positions(sorted(board["position"].dropna().unique()))

    fields: list[tuple[str, str]] = []
    for pos in positions:
        rows = board[board["position"] == pos].sort_values("positional_rank").head(limit)
        if rows.empty:
            continue
        fields.append((pos, _format_field(rows)))

    latest_label = f"{pd.Timestamp(latest):%Y-%m-%d}"
    embeds = render.paginate_fields(
        title=f"Dynasty Rankings — {fmt} ({src})",
        fields=fields,
        footer=render.with_credit(
            f"Source: {src} · Format: {fmt} · Snapshot: {latest_label}",
            render.CREDIT_NFLVERSE,
        ),
    )
    if not embeds:
        raise CommandError(f"No rankings to show for {fmt}/{src}.")
    return embeds


class Rankings(commands.Cog):
    def __init__(self, bot: commands.Bot, cfg: Config):
        self.bot = bot
        self.cfg = cfg

    @commands.hybrid_command(
        name="rankings",
        description="Per-position dynasty board (private to you unless you share).",
    )
    @discord.app_commands.describe(
        fmt="League format: SF (default) or TEPP.",
        position="Filter to one position (e.g. QB, LB). Omit for all.",
        source="Ranking source override (DynastySharks).",
        limit="Players per position (default 10, max 25).",
        share="Post the result publicly in the channel (default: private to you).",
    )
    async def rankings(
        self,
        ctx: commands.Context,
        fmt: str | None = None,
        position: str | None = None,
        source: str | None = None,
        limit: int = _DEFAULT_LIMIT,
        share: bool = False,
    ) -> None:
        await respond_with_embeds(
            ctx, share, build_rankings_embeds, self.cfg, fmt, source, position, limit
        )


async def setup_rankings(bot: commands.Bot, cfg: Config) -> None:
    await bot.add_cog(Rankings(bot, cfg))
