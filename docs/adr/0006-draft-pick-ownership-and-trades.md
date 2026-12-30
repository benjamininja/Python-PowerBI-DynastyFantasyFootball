# Draft-pick ownership and trades: Fantrax's future picks + transaction history

- Status: accepted; built in part. The tables as built are in
  [data-model.md](../reference/data-model.md): the startup grid
  (`dim_draft_pick` here, `fact_draft_pick` today) keeps its slot key, the
  future picks (`fact_draft_pick_future`) have decision 1's identity as their
  key, trades are in `fact_trade_log`, and decision 5's `acquired_by`,
  `acquired_via` and `via_asset_id` do not exist.
- Date: 2026-06-14
- Scope: `dim_draft_pick`, `fact_roster_transactions`, `fact_fantasy_teams`,
  `dim_roster_asset`
- **Supersedes** the slot-keyed `dim_draft_pick` from [ADR-0004](0004-polymorphic-asset-id.md)'s
  Build amendment; **extends** ADR-0004's pick/`trade` design and
  [ADR-0003](0003-event-sourced-roster-transactions.md)'s ledger.
- **Amended 2026-09-27 by [ADR-0016](0016-roster-state-from-snapshot-ledger-is-provenance.md):**
  decision 5's surrogate `transaction_id` is replaced, for Fantrax Roster Moves, by
  the natural key `(txSetId, scorer_id, team_key, event_type)`.
- **Amended 2026-12-26 by the owner, built 2026-12-30
  ([#394](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/394)):**
  the source of a future pick's current owner is the public API's
  `getDraftPicks`, read every day by `04u`. The page `draftPicks.go`, which this
  record first named, needs a sign-in and was never captured. Three things follow:
  - **`04u` stands alone in the Chain `future_picks`,** so a failed read holds
    `fact_draft_pick_future` and never the rosters.
  - **A new pick year waits until its season is published.** The step checks the
    pick years against the published `dim_season`, not the store's. In a run that
    holds `fantrax_core`, `01f` can have written a season that does not publish,
    and a pick row on it would stop every Chain
    ([ADR-0008](0008-regression-testing-standard.md), decision 3 of its amendment).
  - **Owners can be newer than the ledger,** so decision 4's divergence points to
    a missed or mis-parsed `trade` only for days that the ledger covers.
- **Amended 2026-12-26 by the owner (grill [#561](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/561#issuecomment-8099360282)); neither point is built yet:**
  - **A Rookie draft has the same order in all five rounds.** Slot 1 of each round
    is first the same team's, so its picks are 1, 15, 29, 43 and 57. The snake is
    the Startup draft's, and a Dispersal Draft's (bylaws 9.5). A Rookie pick's
    `original_owner` comes from the future-pick table, never from who holds round 1
    ([#393](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/393)).
  - **A Dispersal Draft moves picks with no `trade`.** The picks of the teams that
    join go into its pool, so their current owner changes by that draft, and the
    replay of decision 4 has to know it ([#1038](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1038), only if one is held).
    `original_owner` does not change.

## Context

The ledger-v1 build (ADR-0003/0004, PR #15) shipped picks **slot-keyed** with
`original_owner` NULL and `pick_allocation`/`trade` **dormant** — because the only
captured source, `getDraftResults`, gives each slot's *current* owner but not the
pick's origin, and we had no trade history. The headline goals here —
`original_owner`, faithful `trade` events, and forward-year (2027/2028) pick
inventory — need sources we hadn't captured.

Two Fantrax pages supply them:
- **`draftPicks.go`** (`?season=…&viewType=TEAM&divisionId=…`, per-division) —
  the owner of every pick, current **and** forward, reflecting trades.
- **`transactions/history;view=TRADE`** (per-division) — a faithful, multi-hop
  trade log.

League facts that drive the design: the 2026 **startup** is a one-time 35-round
snake **draft** (not an auction); **rookie drafts thereafter are 5 rounds**;
allocation is deterministic (**one pick per round per team**); 28 teams across 2
divisions; `getDraftResults` is meaningful **only during a live draft**.

Settled via a `/grill-with-docs` session on 2026-06-14. Terms resolved into
[GLOSSARY.md](../../GLOSSARY.md): Original Owner, Current Owner, Trade.

## Decision

1. **Re-key `dim_draft_pick` to `(season, round, original_owner)`** — the glossary
   identity. `overall_slot` and `current_owner` demote to nullable attributes.
   Rationale: forward picks have **no slot** (draft order unset), so a slot key
   cannot represent them; `original_owner` is the trade-stable identity ADR-0004
   promised.

2. **Every pick is a first-class asset** (`asset_id` minted for all picks —
   ADR-0004 Option I). **`pick_allocation` stays dormant**: allocation is
   deterministic, so an allocation *event* carries no information the rule + team
   list don't already give. `dim_draft_pick` is **rule-seeded + trade-updated**,
   not allocation-event-sourced.

3. **`trade` goes live**, event-sourced from `transactions/history;view=TRADE`.
   Grain: **one row per asset leg** in `fact_roster_transactions`, `team_key` =
   receiving team, plus **`from_team_key`** and **`trade_id`** (legs in both
   directions share the `trade_id`). **All legs recorded** (picks *and* players);
   the player-leg **cap recompute** is deferred to the FA/roster-move build.

4. **Ownership SSOT**: a future pick's `current_owner` and `original_owner` are
   **stored from `getDraftPicks`** (the in-season ownership truth, reflecting
   trades); a startup slot's `original_owner` is **deterministic** from round 1's
   order and the snake rule; **trade-replay
   reconciles** against the stored `current_owner` at build time — a divergence
   (logged to `data/review/`) means a missed or mis-parsed `trade`.

5. **Provenance**: a surrogate **`transaction_id`** (monotonic, persisted, never
   re-derived — same pattern as `asset_id`) on the ledger.
   `fact_fantasy_teams.acquired_by` = FK → `transaction_id`;
   `fact_fantasy_teams.acquired_via` = denormalized `event_type`. Draft events
   carry **`via_asset_id`** → the consumed pick asset, materialising the Exercise
   lineage **on the event** (no separate `spent_asset_id` graph on
   `dim_roster_asset`). `acquired_by` points at the event behind the player's
   **current** contract (a drafted-then-traded player → the `trade` event).

6. **Sources & scope**: `getDraftPicks` = pick-ownership SSOT (future picks);
   `getDraftResults`/04w = **live-draft made-pick attribution only**;
   `transactions/history;view=TRADE` = `trade` events. **`CLAIM_DROP` (→ `fa_pickup`/
   `drop`) is deferred** to the FA/roster-move build. **Capture-first**: capture
   both new sources, then build against the real wire shape (no schema-first
   guessing).

## Alternatives rejected

- **Keep `dim_draft_pick` slot-keyed** (ADR-0004 build amendment) — cannot
  represent forward picks (no slot) and breaks trade-stable identity. Re-keying
  restores glossary–code agreement.
- **`pick_allocation` as real events** (strict event-sourcing) — ceremonial rows
  carrying no information beyond the deterministic allocation rule.
- **Separate `fact_trades` table** — splits the SSOT, forces unions to answer
  "what did this team acquire," and contradicts ADR-0003's add-rows-not-tables
  principle.
- **Pure-derived `current_owner`** (replay as SSOT) — a single parse miss silently
  corrupts ownership with no cross-check, and demands a perfectly complete trade
  log. Fantrax-direct + replay-as-check is self-auditing.
- **`getDraftResults` as the in-season ownership source** — only valid during a
  live draft; `getDraftPicks` is the standing ownership SSOT.

## Consequences

- Re-keying migrates the built 2026 `dim_draft_pick` rows (490 × 2 divisions) from
  the slot key to `(season, round, original_owner)`; made-pick fact references
  re-point.
- ~1,260 pick assets minted (uniform Option I). The pick→player Exercise link
  lives on the draft event (`via_asset_id`), surfaced on the roster via
  `acquired_by`.
- `trade` events make pick ownership auditable. The build **asserts** every trade
  leg resolves to a minted `asset_id`, and that replay matches the stored
  `current_owner`.
- Forward seeding = 28 teams × 5 rounds × {2027, 2028} = **280 picks** (plus the
  2026 startup grid already built).
- **Deferred to the FA/roster-move build**: player-trade cap effects and
  `CLAIM_DROP` (`fa_pickup`/`drop`).
- ADR-0004's Build-amendment slot-key note is **superseded** by Decision 1 here.
