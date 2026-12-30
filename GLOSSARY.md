# Dynasty Fantasy Football — Context

Shared language for the league's data model: how players, prospects, draft
picks, contracts, and transactions are named so the code, the docs, and the
owner mean the same thing.

## Language

### Assets & identity

**Roster Asset**:
Anything a team can own and trade as a unit — a signed NFL player, an unsigned
rookie prospect, or a draft pick. The unifying entity above the three identity
regimes the league had grown into.
_Avoid_: holding, property, piece

**asset_id**:
The one stable, permanent identifier for a Roster Asset. It does not change as
the underlying identity resolves underneath it (a prospect signing, a pick being
named); the resolver moves, the asset_id stays put.
_Avoid_: player_id, entity_id

**Draft Pick**:
A commoditized Roster Asset — player-like and tradeable, but with its own
attributes (draft season, round, original owner) and no person behind it until
it is Exercised.
_Avoid_: selection, slot (a "slot" is the position in draft order, not the asset)

**Original Owner**:
The team a Draft Pick was allocated to at its season's creation — one pick per
round per team. Deterministic and **identity-bearing**: it never changes, even
after the pick is traded, and together with (season, round) it identifies the
pick.
_Avoid_: drafting team, holder

**Current Owner**:
The team that holds a Draft Pick now. Moves via Trade, or by a Dispersal Draft;
**not** part of the pick's identity. Equals the Original Owner until the pick
first moves.
_Avoid_: original owner (that's the fixed allocation)

### Asset transitions

**Sign** (a.k.a. graduation):
An unsigned prospect becomes a signed NFL player. **Identity continuity** — the
same real-world person, so the same Roster Asset and the same asset_id; only the
underlying identity resolves.
_Avoid_: convert, promote

**Exercise**:
A Draft Pick is spent to acquire a player. **Consumption, not continuity** — the
pick is retired and a *new* player Roster Asset is born, linked to the pick by
lineage. Not the same asset.
_Avoid_: use, redeem, cash in

**Trade**:
An exchange that moves one or more Roster Assets between two teams. Recorded as
faithful, **multi-hop** history — every hand-change is its own Trade, not a
single net transfer from first owner to last.
_Avoid_: swap, deal

### Rosters & cap

**Roster State**:
Who is on each team right now: every player, their Roster Slot, salary and
contract, as the team's Fantrax roster shows it. Read directly, never rebuilt by
replaying Roster Moves. The current one is kept all year; one per regular-season
Scoring Period is kept alongside it. A Scoring Period's Roster State is the
roster as it stood when that period's lineups locked, not at the period's end.
_Avoid_: current roster derived from the ledger, lineup

**Roster Slot**:
Where a player sits on a team: **Starter**, **Bench**, **IR** or **Minors**.
Only Starters score. Fantrax calls Starter "Active" and Bench "Reserve"; those
words are not used here. Not the NFL injury designation (Questionable/Doubtful/
Out), which belongs to the player, not the slot. The Minors slot is not the
Minor contract: a Minor player can sit in any slot. Only the Minors and IR
slots take a player's salary off the cap (owner's ruling, 2026-10-12; Fantrax
charges IR and is treated as wrong on this).
_Avoid_: active, reserve, roster status, injury status

**Minors Eligibility**:
Whether a player is still inside the prospect window: career plus current
regular-season games played of 20 or fewer (game 21 is not eligible; bylaws
section 3.4), as Fantrax computes it and as `02j` counts it from nflverse. A
flag on the player, league-wide, whether rostered or not. It lets a team use
the Minors slot but doesn't make them.
_Avoid_: Yo-Yo status, minor (that's the contract)

**Minor**:
The contract a minors-eligible player holds when acquired through the startup,
rookie or auction draft, or when claimed as a dropped Minor still eligible. A
free agent never acquired that way stays on `FA`, even when eligible. The stage
before `1st`: off the 3-year clock, and dropping the player costs 0% (as a
`1st` the 50% penalty applies). The player moves to `1st` in the Scoring Period
after they pass 20 games (game 21), with the same salary, and that season is
year 1. A player on no roster in a Conference when a new season starts on
March 1 is a plain free agent there, and the contract resets, a dropped Minor
included (owner's ruling, 2026-12-26). Inside one season a drop keeps the
contract.
_Avoid_: Minors (that's the slot), stash, minor-league contract

**Roster Move**:
One team gaining or losing one player — a claim, a drop, or one leg of a Trade.
The record of *how* and *when* a player arrived or left. Identified by the
Fantrax transaction it came from plus the player, team and kind of move; an
Inferred Move has no transaction and carries an id of its own. Each
takes effect in one Scoring Period, which Fantrax records: a move made after a
period's lineups lock takes effect in the next one.
_Avoid_: transaction (Fantrax groups several moves under one), event

**Stint**:
One unbroken stay of a player copy on a team. It starts with the Roster Move
that brings the copy in (a draft pick, a claim or a trade) and ends with the
next one that takes it out (a drop, a trade away, or a roster handed in to a
Dispersal Draft). A re-claim by the same team starts a new stint.
_Avoid_: tenure, ownership period

**Period Scoring**:
The points a player earned in a Scoring Period while on a team. The team is
whichever team had the player that period, not the one that has them now. It is
recorded for every rostered player, but only a Starter's points count toward the
Team Score. Fantrax scores each stat separately, so Period Scoring is broken down
by Unit; the individual stats are not kept.
_Avoid_: weekly stats, fantasy points (unqualified)

**Unit**:
The phase of play a stat, a point or a snap belongs to: **Offense**, **Defense**
or **Special Teams**. Scoring stats take Fantrax's offense/defense grouping,
except Return Yards and Blocked Kicks, which are Special Teams (the only special
teams stats the league scores). Snaps are counted per Unit by the NFL. The
baseline's **Special teams** Category Group holds the same two stats.
_Avoid_: side, phase, stat group

**Dead Money**:
Cap charged to a team for dropping a player on a guaranteed contract. It follows
the rest of the contract: each remaining guaranteed contract year charges its own
rate in its own season, to the dropping team, even if the player is later
re-claimed. Trades never create it. Only a drop that ends a stint creates it: a
drop by a team the ledger never saw acquire the player charges nothing.
Dropping a player from the IR slot still creates it. Handing in a roster to a
Dispersal Draft doesn't, and earlier Dead Money stays with the team, also under
a new owner. Stored in `fact_dead_money`, one row per season charged, and a
season's cap figures carry only that season's rows.
_Avoid_: cut penalty, cap hit (that's a rostered player's charge)

**Cap Hit**:
What a rostered player charges against this season's cap: the full salary, or
nothing while the player sits in the Minors or IR slot. The contract never
exempts anyone. Computed in one place for the ETL (`notebooks/etl_cap.py`) and
stored on `fact_fantasy_teams`.
_Avoid_: dead money (that's a dropped player's charge), salary (charged or not)

**Cap Room**:
What a team has left under the cap for a season: its cap and, this season, the
cap it bought through a Reinvestment Tier (bylaws 11.2), minus charged salary
and that season's Dead Money. Published in
`fact_team_cap`, this season and next. This season is the one on the roster table,
never the calendar. Fantrax's own figure is **Salary Remaining**, which also
charges IR salary.
_Avoid_: remaining cap, cap space

### Drafts

**Draft**:
A transaction that moves players to teams by pick: the Startup draft once, a
Rookie Draft each year, and a Dispersal Draft when one is held.
_Avoid_: auction (that's the FA Auction, by bid)

**Rookie Draft**:
The yearly draft of new NFL players, five rounds (in 2027 from June). The order is
the same in every round. A picked rookie is on the team, on `Minor`, from the
pick; there is no signing.
_Avoid_: snake (that is the order of the Startup draft and of a Dispersal Draft)

**Dispersal Draft**:
A draft among the teams that choose to join it, when a team has lost its owner and
enough teams want it. The pool is the rosters and picks of those teams and of the
team with no owner, and every free agent. A player from a roster keeps his salary
and contract years.
_Avoid_: redraft, expansion draft

**Skipped Pick**:
A draft slot whose turn passed with no player.

**Frozen Draft**:
A completed draft, never rewritten.

**FA Auction**:
The annual Fantrax auction after the Rookie Draft, where free agents are won by
bid. A win is a new 3-year contract at the bid, or `Minor` if the player is still
eligible, whatever contract he was dropped on.
_Avoid_: draft

**Cut Day**:
The last day to release a player into the FA Auction. A release on it is an
ordinary drop at the usual rate.
_Avoid_: free release, amnesty

### Results

**Team Score**:
A team's points for a Scoring Period: the sum of its Starters' Period Scoring.
It is Fantrax's matchup score, and it decides the Matchup.
_Avoid_: total points, team fpts

**Matchup**:
Two teams from the same Conference playing each other in one regular-season
Scoring Period. Every team has exactly one per period, and the higher Team Score
wins.
_Avoid_: game, fixture, head-to-head

**Standings**:
The teams in order as of a Scoring Period: by win percentage, then by points
for, both worked out from Matchups up to that period. The order runs across
both Conferences, 1 to 28. Nothing is stored. The rule gave Fantrax's own order
for every team in every period measured (periods 1 to 3 of 2026); no two teams
have yet tied on both, so Fantrax's deeper tiebreaks are unobserved. Fantrax's
playoff odds and its Salary Remaining are not part of Standings.
_Avoid_: table, leaderboard, power rankings

### Storage

**System of Record**:
The one store whose rows are the truth: Supabase Postgres (ADR-0014). Every
ETL write goes through the storage seam into it, and its constraints reject bad
rows at write time.
_Avoid_: master, source of truth (ambiguous with upstream sources like Fantrax)

**Published Snapshot**:
`data/*.parquet`, exported from the System of Record one Chain at a time, only
after that Chain commits and passes its Gate checks, then committed to git. The
only thing Power BI, the bot and trade-bud read, so they keep serving if the
database pauses.
_Avoid_: backup, mirror, cache

**Roster Capture**:
One saved copy of all 28 rosters as the Daily Run read them, with one row per
player and Conference, kept for good. A dropped player has a row with no team.
_Avoid_: snapshot (that's the published data), Roster State (the current one
and one per Scoring Period)

**Inferred Move**:
A claim, drop or trade worked out from two Roster Captures, not read from
Fantrax's transactions. Its id starts with `diff:`. It is **covered** once the
older file of a download by hand was made after the later capture, unless the
loader left out a row that names the player. Until then it is **pending**. A
covered move is **confirmed** (the file holds the same move), **corrected** (the
file explains the change by other moves) or **unconfirmed** (it explains
nothing). The file's rows replace the first two (ADR-0016).
_Avoid_: estimated move, guess

### Checks

**Chain**:
A group of pipeline steps whose tables publish together or not at all, such as
the Fantrax core or the rookie scrapes. `docs/data_model.yml` lists them all. A
failed Chain keeps its last good tables, and as a rule the others still publish
(ADR-0008, decision 3, has the exception).
_Avoid_: run (one run holds several Chains), job, group

**Gate check**:
A check that fails when the pipeline itself produced something broken or
incomplete: a step failed, a key repeats, a table collapsed, coverage is
missing, a column changed shape. It blocks its Chain from publishing.
_Avoid_: test, assertion, blocking review

**Review check**:
A check that fails when the data faithfully mirrors Fantrax but disagrees with
what the league expects, such as a contract that doesn't match Minors
Eligibility, or an unmapped key. It files a finding for a person and never
blocks a publish. A finding can wait out a grace period before it is raised.
_Avoid_: warning, error, Drift (Drift is one kind of Review finding)

**Close check**:
A check that must pass before an Update-Set goes from closing to closed: every
team's roster present, every Starter scored, team totals matching Fantrax.
Until it passes, the Update-Set stays closing.
_Avoid_: final check, freeze check

**Terms check**:
The dated record of a Source's terms or licence: the verdict (unresolved,
permitted or rejected), when it was last checked, what was done and the URLs
read. We judge a Source by the terms of the place we read it from, not of a site
upstream of it. A Source is re-checked once per season, before the rookie
draft, in the check month set on `CFG` (May by default), not every 6 months. One
never checked, or past its next check, is counted in one advisory line and never
fails a run.
_Avoid_: licence review, compliance check

**Security check**:
The dated, per-host check made before anyone reads a page on the host, on the
same date as the Terms check and before the first read of any new host: Safe
Browsing (with three test-page controls), DNS, TLS, HSTS and registration age.
The script writes facts and flags; the owner confirms the block.
_Avoid_: virus scan, safety review

**Policy capture**:
The private verbatim copy of a document we read (terms, privacy, licence), kept
in the gitignored `data/review/policies/` and never in the repo. The public
record carries only the quotes and its SHA-256.
_Avoid_: terms archive, snapshot (that's the published data), backup

### Flows

**Domain**:
One of five groups a flow belongs to: League, Rosters, Players, Rookies, Apps.
League is the league's setup and reference data (calendar, periods, teams,
contract types, positions, schools, NFL teams). Rosters is what teams hold, how
players move to them (drafts, auctions, trades, claims, drops), and what teams
pay (ledger, dead money, cap, future picks). Players is who players are, how
they perform and how the market values them. Rookies is the incoming draft
class. Apps is what is built on the Published Snapshot (trade-bud, the Discord
bot, Power BI), plus the steps only they read.
_Avoid_: area, layer

**Source**:
The outside system or systems a flow reads. _Derived_ when the flow reads only
stored tables.
_Avoid_: provider, feed

**Depends On**:
The flows that must finish before a flow runs.
_Avoid_: needs

**Run Tier**:
0 for a flow that depends on nothing, otherwise one more than the highest tier
it depends on. Computed from Depends On, never typed.
_Avoid_: stage, level, order

**Cadence**:
How often a flow runs: Daily, Close Day, **Annual** (on a named league event,
not a calendar date) or **Manual** (on demand by design, with the reason
recorded), optionally within a season window.
_Avoid_: schedule, frequency

### Time

**Season** (`season_id`):
A league year that straddles two calendar years, written `"2026-2027"`. The
fantasy season runs Mar 1 of the start year through the last day of February of
the end year; the NFL season sits inside it.
_Avoid_: year, draft_year, bare calendar year

**Scoring Period** (`period`):
Fantrax's week: the unit every in-season fact is keyed and bounded by
(`season`, `period`). Same thing as Fantrax's roster period. Not the NFL week —
periods start mid-week and the playoffs (P13–17) need not map one-to-one.
Playoff periods are on the calendar but have no Update-Set.
_Avoid_: week, NFL week, gameweek

**Update-Set**:
The durable record of one Scoring Period. It moves through three states:
**open** (the period is in play; refreshed every run), **closing** (the period
has ended, judged on the league's Eastern clock; still refreshed so stat
corrections land) and **closed** (the following period has ended and its Close
checks pass; frozen). A closed Update-Set changes only by an explicit re-close.
Only regular-season periods have one. A period's Period Scoring and Matchups
are first recorded once its games are all final, which can be while it is still
open.
_Avoid_: weekly snapshot, week-closed data

**Drift**:
A difference between a closed Update-Set and what Fantrax reports now for that
period. Raised as an alert, never auto-applied, because history must not change
silently.
_Avoid_: correction (that's the normal change a closing period absorbs)

**Daily Run**:
The one scheduled run a day.
_Avoid_: weekly run

**Close Day**:
The day after a Scoring Period ends (Eastern clock), or the league's fixed
weekday off season.

**Weekly Final**:
The one snapshot a week kept in history, from the last good run before the next
Scoring Period (or week, off season) begins.
_Avoid_: weekly snapshot, daily history

**Pre-Game Run** (unused since 2026-11-08: only KTC used it, and KTC is rejected, #423):
The Daily Run on the morning of the week's first NFL kickoff.

**Post-Game Run** (unused since 2026-11-08: only KTC used it, and KTC is rejected, #423):
The Daily Run on the morning after the week's last game.

**Capture** (unused since 2026-11-08: only KTC used it, and KTC is rejected, #423):
Which snapshot of a week a ranking is: `weekly`, `pre_game` or `post_game`. The
Weekly Final is one snapshot per week per Capture.
_Avoid_: snapshot type, version

### Teams & divisions

**Conference**:
The stable half of the dual-conference league, identified `A` / `B`. Membership
and the `A`/`B` code do not change season to season.
_Avoid_: division (that's the seasonal label, below)

**Division**:
The **seasonal display name** of a Conference (`Riddell` / `Wilson` for
2026-2027) — themed and allowed to change between seasons. Resolved per season,
not a fixed team attribute, and taken from Fantrax.
_Avoid_: conference (that's the stable code), bracket, group

**Owner Manifest**:
The team/owner registry — names, abbreviations, manager contacts, and the
team_key ↔ Fantrax pairing. Fantrax is its upstream source of truth; the league
Google Sheet is a field-scoped synced mirror. Its manager contacts are Owner
PII.
_Avoid_: roster (that's players on a team), team list

**Owner PII**:
The link from a team to a real person: the person's human name, email and
Fantrax username. Kept in one protected table only; never in the Published
Snapshot, raw payload storage, docs or commits. Team names, abbreviations and
Fantrax team ids are public league identity, not Owner PII — even when a team
name contains a person's name.
_Avoid_: owner (that's the team, as in Original/Current Owner), user data

### The owners' app

**Contract Choice**:
What a team decides for one rostered copy at a deadline: re-sign or decline a
Year-2 player, keep or let go an FA copy. A value is always recorded; nothing is
deleted.
_Avoid_: selection, pick (a pick is a Draft Pick)

**Choice Window**:
Where one season's choices of one kind stand against the clock: **none** (no
deadline set; closed to all), **open** (owners choose), **passed** (owners are
locked and the choices are public) and **final** (no one changes anything; the
rollover reads them). These four states are the app's phases.
_Avoid_: deadline status, season phase (say which window)

**App Role**:
What a signed-in person may do: **owner** (a person linked to a team),
**commissioner** or **app admin**. A signed-in person with none is a
**stranger**. One person may hold several. Here an owner is a person; in
Original Owner and Current Owner it is a team.
_Avoid_: user type, permission level

**Role Switch**:
A person choosing which of their own App Roles is active. It narrows what the
page shows and gives no power.
_Avoid_: impersonation

**View-As**:
An app admin seeing the page as another role or team sees it, read-only and
masked: who has access and what exists, never another team's private Contract
Choices.
_Avoid_: impersonation, act-as (acting as another person exists only on made-up
data, in tests)

**Commissioner Action**:
One batch of changes a commissioner makes to one team's Contract Choices, with
one reason from a fixed list and one dated note. Before a deadline it is written
blind: the commissioner is never shown what the owner had entered.
_Avoid_: correction (that word is taken by stat corrections), override

### Valuation & trade diagnostic

**Stance**:
A manager's strategic orientation (`contending`, `balanced`, `future`) that
selects valuation boards, age multiplier curves, and draft pick scalars in
`mouserat_trade-bud`.
_Avoid_: mode, phase, team state

**Position Ceiling**:
The positional scarcity multiplier derived per-conference from replacement-level
VOR (`ceiling = sqrt(max_fpts - replacement_fpts)` rescaled top = 100) to balance
offensive and IDP asset values without inflating overall rankings.
_Avoid_: position weight, tier multiplier

**Pick Stance Scalar**:
A stance-specific multiplier (`contending` 0.85, `balanced` 1.00, `future` 1.25)
applied to draft pick curves to reflect temporal team goals.
_Avoid_: pick tax, pick bump

**Commensuration**:
Mapping player and draft pick values onto one currency, so a mixed package can
be summed at all. A source that quotes both in the same native units (DynastySharks'
`ds_value`) is what makes it possible. **Built
2026-08-01 (#49)**: a pick's percentile within its source's covered player
pool maps onto our-scale player value at that same percentile (quantile
mapping), clamped at the anchoring pool's own max; players fold their
age tilt into the rank pre-ceiling instead of the finished value. Both are
now capped at 100 by construction. ADR-0013 decisions 4-5.
_Avoid_: dual scale, uncalibrated sum

**Baseline**:
Our own source, `MouseRatPresents_Baseline`: nflverse counts scored with the
league's Fantrax rules, projected forward by position and age. It gives each
player points per game for the next three seasons, a positional rank and a share
of points by Category Group; it gives no blended value. Fantrax stays the
authority for league points; a drift check holds the baseline to it. ADR-0023.
_Avoid_: composite (that is the blend of other sources), our rankings

**Scoring Category**:
One stat the league scores, such as solo tackles or passing yards, with its
points by position as Fantrax's `getLeagueInfo.scoringSystem` states them. The
rules are read on every run, never typed.
_Avoid_: stat, scoring rule (unqualified)

**Category Group**:
One of seven buckets every Scoring Category belongs to: Passing; Rushing;
Receiving; Special teams; Defense, tackles; Defense, big plays; Other. A
transformer table assigns them, so a new category adds a row, not code. Not the
same as a Unit, which has three values.
_Avoid_: stat type, Unit (for this)

**Yardstick**:
The yearly judgment of a ranked list against the season it predicted: Fantrax
points per game by Fantrax position, over players with 8+ games, as Spearman's
rho and the hits of the list's top 12 and top 24. Published each year as a dated
page under `docs/`, whatever it says about the baseline.
_Avoid_: accuracy score, leaderboard

