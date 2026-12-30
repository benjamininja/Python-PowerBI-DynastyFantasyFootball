# `Minor` is a pre-1st contract stage

- Status: accepted. *Amended 2026-11-14 (#544): the eligibility limit is 20 games, and a pure free-agent claim stays `FA`; see the amendment below. Amended 2026-12-23 (#524): after Fantrax's last list, nflverse's count is the verdict; see the last amendment. Amended 2026-12-25 (#967): the last verdict carries across a season; see the last amendment.* Designed through HITL grilling on 2026-10-02. Built 2026-10-03 (#113): the `dim_contract` row and `02d` contract sourcing. *Decision 4's contract-mismatch check is built (#545): the Review check `minor_contract` files both directions, from the same rows as the commissioners' Minor to 1st list (`fact_contract_move`).* The `contract_year` clock is still unbuilt. *The season rollover is recorded in [ADR-0024](0024-season-rollover-2027.md) (#558).*
- Date: 2026-10-02
- **Supersedes the headline of** [ADR-0011](0011-minors-is-placement-not-contract.md) ("there is no Minor contract type"). The rest of ADR-0011 stands: `04v` is read-only, the repo has no Fantrax write path, IR charges full salary, and only the Minors slot is cap-exempt. *2026-10-14 (#97): the IR part no longer stands. By the owner's ruling of 2026-10-12 the IR slot is cap-exempt too; dropping an IR player still creates Dead Money ([ADR-0016's #97 amendment](0016-roster-state-from-snapshot-ledger-is-provenance.md#amendment-2026-10-14-the-cap-module-the-current-roster-and-the-cap-table-97), decision 3).*
- [ADR-0010](0010-minors-stash-season-boundary.md) stays superseded. Its stash rule does not come back (decision 5).
- Settles [ADR-0018](0018-supabase-schema-and-rls.md) decision 6: the `contract_id` FK is no longer provisional once `dim_contract` has its `Minor` row.
- Scope:
  - `notebooks/01b_dim_contract_seed.ipynb` (`dim_contract`)
  - `notebooks/02d_fact_roster_transactions.py` (contract on each Roster Move)
  - the #88 post-run checks
  - `GLOSSARY.md`

## Context

- ADR-0011 rested on the 2026-07-18 capture: 987 `1st` and 5 `FA` contracts, zero `Minor`. That capture was right for its day.
- The in-season capture (#79, [findings §4](../research/inseason-schema-extraction.md)) shows a `Minor` contract on 351 roster rows in period 1 and 349 in period 3.
- `Minor` tracks eligibility, not placement:
  - 349 of 351 `Minor` rows are minors-eligible.
  - In period 3, only 138 `Minor` players sit in the Minors slot. The others are Starter (76), Bench (110) and IR (25).
- The other commissioner settled on the fluid design. `Minor` is the contract for anyone inside the eligible window. The Minors slot is where a team holds players off the cap, and players move in and out of it freely.
- `dim_contract` has no `Minor` row (10 rows: `1st`–`6th`, `Tag`, `X`, `FA`, `Pick`), so about a third of Roster State contracts find no match.
- `02d` stamps `contract_id = "1st"` on every drafted player and `FA` (or the inherited contract) on claims. That is wrong for eligible rookies.

## Decision

1. **`Minor` is a contract: the stage before `1st`.** A player holds it while minors-eligible (career plus current regular-season games played ≤ 19, computed by Fantrax; *20 since the 2026-11-14 amendment below*). Three concepts stay separate:
   - **Minors Eligibility**: a flag on the player.
   - **Minor**: the contract.
   - **Minors**: the Roster Slot. It is the team's lever and the only cap exemption.
   - *Amended 2026-11-12 (#524, planner ruling, the games rule of #473 Q7): eligibility is also computed from nflverse, by `02j`, for every player in the pool. A game counts when the player has a regular-season game with a snap from 2012 on (`load_snap_counts`, any Unit), or a regular-season stats row before 2012. A playoff game never counts, as the league's setting reads "regular season". The player is eligible while the count is 19 or fewer (20 since the 2026-11-14 amendment below). `02d` keeps reading Fantrax's eligibility for the `Minor` default (the owner's ruling on PR #535, 2026-11-12: the nflverse count differs from Fantrax's on 56 players, nearly all 1 to 2 games over the limit, and Fantrax's own GP is blank in the snapshot). The `minor_drift` Review check (ADR-0008 decision 9) files each disagreement. After a week of drift data the switch of `02d`'s read to nflverse comes to the owner, before 2026-12-03 or after 2027-01-07; `04v` retires at that switch window.* *Superseded in part by the amendment of 2026-12-23 below: `04v` retired on 2026-11-28 (#760), and nflverse's count is the verdict after Fantrax's newest list.*
2. **A Minor drop costs no Dead Money.** `cap_hit_pct = 0` and `guaranteed = False`, the same terms as `FA`.
3. **A Minor player moves to `1st` immediately, mid-season,** in the Scoring Period after they pass 19 games (*20, so at game 21, since the 2026-11-14 amendment below*). That season counts as year 1 of 3. The salary carries over unchanged.
4. **Contracts are observed, never derived.** The contract always comes from Fantrax's Roster State. A post-run check (#88) files each mismatch to `ops.review_check`, and it never blocks the run. The mismatches are:
   - an eligible player on `1st` or `FA`;
   - an ineligible player on `Minor`.
5. **Any eligible player is on `Minor`,** however they were acquired: draft, auction or claim. *(Amended 2026-11-14: only a draft or auction acquisition, or a dropped Minor claimed while eligible; see the amendment below.)* Protection follows eligibility, not a team's stash, so ADR-0010's season-boundary stash rule stays dead.
6. **`02d` takes each Roster Move's contract from the latest Roster State at or before the move.** A default applies only when there is no snapshot to read: the preseason draft history, or a claim and drop inside one period. *The per-period Roster State is `fact_roster_state` ([ADR-0016's 2026-10-03 amendment](0016-roster-state-from-snapshot-ledger-is-provenance.md#amendment-2026-10-03-in-season-fact-model-81), decision 3), which replaces `fact_roster_placement`.*
   - Default: `Minor` if the player is eligible. Otherwise `1st` for a drafted player, or `FA`/the inherited contract for a claim.
   - The hard-coded `CONTRACT_ID = "1st"` becomes that fallback.
   - *Built in #113, with these rules settled on 2026-10-03:*
     - *The preseason snapshot is not read (owner's decision). It was taken before Fantrax moved eligible players to `Minor`, so it shows `1st` on players who were `Minor` by week 1. Only in-season snapshots count, and every preseason move takes the default.*
     - *A move reads only snapshots captured before its own day and inside the copy's current stint on the team: stint start ≤ capture day < move day (owner's decisions, after the `cap-ledger-auditor` review).*
       - *`04v` stamps a snapshot with the day it ran, so a capture dated the move day may have been taken after the move.*
       - *A copy dropped and claimed back starts a new stint. A snapshot from the old one can show a contract the player has since left.*
       - *A draft pick and a claim start a stint, so both always take the default.*
       - *A copy with no stint on record (the ledger never saw it join the team) reads any snapshot before the move day.*
     - *A snapshot row with a blank contract or no capture date is not an observation.*
     - *These rules cover the contract only. Salary is sourced on its own (#125): a draft pick or a claim reads the first snapshot after the move, inside the stint it starts, and the preseason snapshot is read for it. Its salaries match the in-season rosters.*
     - *A player is eligible on the day of a move if either neighbouring eligibility snapshot lists them: the first one on or after the move day, or the last one before it (owner's decision).*
       - *Games played only grow, so a player eligible later was eligible that day.*
       - *A player listed before the move and not after it graduated in between, on an unknown side of the move. The earlier list stands.*
       - *`02d` prints how many moves the earlier list decided, in two counts: moves made after the newest snapshot, and moves by a player who had dropped off the next one.*
     - *`02d` warns when a move takes the default more than 8 days after the newest eligibility snapshot. The label is kept (owner's decision).*
     - *An ineligible player whose inherited contract is `Minor` gets `1st`: they graduated (decision 3).*
     - *A trade with no source row and an ineligible player keeps an unknown contract. Nothing is invented.*
     - *Amended 2026-10-04 (#117): the lookup reads `fact_roster_state`, by the Scoring Period Fantrax says the move takes effect in, not by capture day ([ADR-0016's amendment](0016-roster-state-from-snapshot-ledger-is-provenance.md#amendment-2026-10-03-in-season-fact-model-81), decision 3). It needs the copy on the move's team (the "from" team for a trade). The day rules above are replaced:*
       - *A trade and a drop read the latest Roster State inside the copy's stint and before the move's period: stint-start period ≤ p < move period.*
       - *A draft pick and a claim no longer always default (owner's decision, 2026-10-03). Each reads contract and salary off the first Roster State inside the stint it starts: move period ≤ p < the period the copy next leaves the team in. A draft pick takes effect in period 1. The default applies only when no such row exists: a copy that left before a roster showed it.*
       - *The preseason capture is still never read for a contract. It now lives in `fact_preseason_salary`, which holds salaries only. (Amended by #96, below.)*
       - *The eligibility rules above are unchanged, and the eligibility captures are read for the draft's own season only.*
     - *Amended 2026-10-04 (#96, owner's decision): the preseason capture is read for a contract, by a stint that only that capture saw. A draft pick or a claim that no Roster State row covers takes the capture's contract when the capture was taken inside the stint the move starts (after the move day, before the copy next left the team): `Minor` if the player is minors-eligible, else the contract the capture shows. `fact_preseason_salary` gains `contract_id` for it.*
       - *Measured 2026-10-04 against Fantrax's Salary Remaining: four claims the capture shows on `1st` were dropped before a period-1 roster showed them. The ledger had them on `FA`. Half their salary is the whole of Fantrax's gap on the two teams that made them, to the dollar.*
       - *Eligibility wins over the capture. It predates the `Minor` label (987 rows on `1st`, 5 on `FA`), and the minors-eligible players it shows on `1st` were dropped and not charged.*
       - *A Roster State row still wins over the capture. A trade or a drop reads nothing new: it keeps the contract of the stint it ends.*
       - *The ledger's `contract_source` records where each row's contract was read: `roster_state`, `preseason` or `default`. A trade or a drop with no Roster State row of its own carries the source of the stint it ends.*
       - *An eligible player's `Minor` is `default`, whether or not the capture shows the stint (owner's decision, 2026-10-04, after the `cap-ledger-auditor` review). Eligibility set it, not the capture. The capture still gives that stint its salary.*
7. **`dim_contract` gains one row:**

   | contract_id | contract_type | contract_label | salary_type | contract_year | total_years | cap_hit_pct | guaranteed | cap_exempt | min_salary |
   |---|---|---|---|---|---|---|---|---|---|
   | `Minor` | `minor` | Minor | Fixed Salary | NULL | NULL | 0.0 | False | False | NULL |

   - NULL years mean open-ended and off the clock. A player can stay on `Minor` across seasons, for example a rookie who is injured.
   - `cap_exempt = False` because the contract never exempts anyone; only the Minors slot does.
   - *Built in #113. Both year columns are nullable integers (`Int64`), so the NULLs do not turn them into floats.*
   - *`dim_contract.cap_exempt` is True on `FA` and `Pick` and read by nothing. The owner chose to document it as a descriptive flag rather than drop it (2026-10-03).*

## Amendment 2026-11-14: the Minor ruling (#544)

Ben's Minor ruling of 2026-11-14 ([#116 comment](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/116#issuecomment-6880314749)), checked against the [2026-27 bylaws](../league/BYLAWS-2026-27.md), amends decisions 1, 3, 5 and the default of 6. Where the decisions above say 19, claim or "any eligible player", this amendment wins.

1. **Eligibility is 20 or fewer games (decision 1).** A player with 20 or fewer career-plus-current regular-season games is Minor-eligible; game 21 is not. This is bylaws section 3.4, "(20 NFL games played)". The 19 in decisions 1 and 3 was off by one. Fantrax's own list agrees: at 20 nflverse games, 20 of 22 players are still listed as eligible; at 22 or more, none are. `02j`'s `GAMES_LIMIT` is 20.
2. **Who gets a Minor (decision 5, and the default of decision 6).** Only an eligible player acquired through the startup, rookie or auction draft. A free agent never acquired that way stays on `FA`, even when eligible: a pure free-agent claim takes `FA`. This reverses decision 5's "or claim" for pure free agents. The bylaws do not state this yet (the next edition's wording, not this ticket). Bylaws section 5.4 keeps a contracted player's terms through waivers, which is why a dropped Minor keeps its contract (rule 5).
3. **Graduation (decision 3).** At game 21 a Minor becomes a `1st` in the next Scoring Period. That season is year 1 of 3 and the salary carries over.
4. **Cut cost (decision 2).** A `Minor` drop costs 0%. As a `1st`, the 50% penalty applies (bylaws penalty table: `Minor` 0% cap hit, non-guaranteed).
5. **Drop and claim.** A dropped Minor claimed by another team while still eligible stays `Minor` on the new team until game 21, then becomes a `1st`. A full season unrostered in free agency resets the contract (bylaws section 12.5). *Replaced 2026-12-26 (#553, Ben's answer by button, "March 1"): a player on no roster in a Conference when a new season starts on March 1 is a plain free agent there, a dropped Minor included. Whoever gets him next starts a new contract: the old label is gone, not carried until a whole season has passed. Inside one season a dropped player keeps his contract and salary (bylaws 5.4 and 12.5), and the team that dropped him still pays its Dead Money in the next season. A contract Fantrax shows still wins over the ledger's rule (decision 4). Bylaws 12.5 gets this wording in the next edition (#116).*

`02d`'s default follows: `Minor` for an eligible draft pick or auction win; for a claim only when the claimed copy's contract is `Minor`; `FA` for a pure free-agent claim. A contract read from Roster State still wins. A contract dropped and claimed in a later season is settled by bylaws §12.5 and §5.4: it carries until the copy spends a whole season unrostered. `02d` still carries a contract only within one season, which is narrower. No leg crosses a season yet, and #553 fixes this before the first 2027-28 move. *Amended 2026-12-26 (#553): nothing to fix there. By rule 5's replacement above, a season starts on March 1 and a player on no roster then is a plain free agent, so `02d` carries no contract across the boundary, and its same-season rule is the rule. A claim after March 1 of a player dropped in an earlier season is `FA` at the league minimum, a dropped `Minor` included; a copy held over March 1 keeps its contract when it is dropped and claimed later in the new season. Tests hold both.*

An eligible copy that Roster State shows on `1st` and a later drop finds with no covering row is dropped on `1st` and charged 50%: decision 4 (contracts are observed) and decision 6 (a drop keeps the contract of the stint it ends) apply, and rule 4's 0% covers a copy that holds `Minor`.

## Amendment 2026-12-23: after Fantrax's last list, nflverse's count is the verdict (#524)

The owner's answer of 2026-11-29 on #524, option A ("q1. A (nflverse)"), after the planner laid out the counts. `04v` was a signed-in pull and was retired by the ruling of 2026-11-28 (#760), so Fantrax's eligibility list stopped at its newest capture, 2026-11-22. nflverse's count goes on every period. This replaces the second half of decision 1's amendment of 2026-11-12 (the switch of `02d`'s read after a week of drift data); the rest of that amendment stands.

1. **Fantrax's lists stand for the days they cover.** A move or a day on or before Fantrax's newest capture reads what it read before. No published ledger row changes.
2. **After Fantrax's newest capture, nflverse's count is the verdict:** eligible through 20 career regular-season games (the amendment of 2026-11-14), counted by `02j`'s rule.
3. **A player nflverse cannot place keeps Fantrax's last verdict:** a scorer with no `gsis_id` in `dim_fantrax_crosswalk`, or a `gsis_id` outside nflverse's pool on that capture.
   - *Amended 2026-12-25 (planner's ruling on N1 of PR #938, #558): in a new season the last verdict is the last merged one, so it can be nflverse's. The new season's own list decides every player it can place. A player it cannot place keeps the verdict he had on the last entry of the season before.*
4. **Every reader follows the same rule, from one function** (`etl_minor_eligibility`): `02d`'s default contract, the commissioners' contract lists (`02k`), next season's labels (`02m`, through `etl_rollover`) and the `minor_contract` check. The list stays one set of eligible scorer ids per capture day, so `eligible_at` is unchanged; nflverse adds one entry per capture day after Fantrax's newest, and `stale_capture` measures from the newest entry. The Minor to 1st reason names the source that says a copy is due.
5. **`minor_drift` is unchanged.** It compares the two sources on Fantrax's newest day, so with no nflverse capture within a day of 2026-11-22 it reads "not compared", files nothing and clears nothing.

The cost the owner chose with the counts in front of him: nflverse can count a player past game 20 a game or two before Fantrax's site does (8 known cases in about 3,160 listed players, 1 of them rostered). Nothing here makes `02d` run on the schedule (#760); `02k` is a step of the Daily Run (#961). The first effect is the `minor_contract` Review check: the scheduled run checks every table of a Chain that had a step run, and `fantrax_core` ran on 2026-12-22. On the published tables the check moves from 99 to 126 findings (28 new, 1 cleared), so the first Daily Run after the merge files about 28 new Review findings, which the Tuesday digest counts. They are the copies past game 20 by nflverse's count, they block nothing and no published table changes. The hand load's first real write is the second effect.

## Alternatives considered

- **`Minor` as a label that mirrors eligibility,** priced like `1st`. Rejected: the contract has terms of its own (no dead money, off the clock).
- **50%/40% Dead Money on a Minor drop,** as for `1st`. Rejected by the owner: a prospect can be dropped for free.
- **Graduation at season rollover.** Rejected by the owner: `Minor` ends the period after eligibility ends, and that season is year 1.
- **Graduation whenever the commish sets it.** Not chosen as the rule. Decision 4 covers the lag in practice: the ETL reads what Fantrax shows, and the drift check catches a missed flip.
- **Deriving the contract from eligibility in the ETL.** Rejected: it gives two contract truths. **Observing with no check** was rejected too: mismatches would go unseen.
- **Claims stay on `FA`.** Rejected: the eligible window, not the acquisition route, decides the contract.
- **Moves carry no contract.** Rejected: a claim and drop inside one period would have nothing to price. **Deferring to #81** was rejected too: #81 needs this settled first.
- **Re-valuing salary at graduation.** Rejected: it would change the cap mid-season with no rule to drive it.
- **`0/0` or `1/1` years.** Rejected: `0` reads oddly, and `1/1` implies a yearly renewal that does not happen.
- **Rewriting ADR-0011 in place, or fully superseding it.** Rejected: rewriting loses the July reasoning, and full supersession duplicates the parts that still stand.

## Consequences

- **The cap path is unchanged.** Only the Minors slot is exempt, in the same four places ADR-0011 lists: `capmath.py`, `02e`, and the `Active Roster Salary` and `Remaining Salary Cap` measures. *Amended 2026-10-14 (#97): the Minors and IR slots are exempt, and the ETL's rule lives in one place, `notebooks/etl_cap.py`, which stamps `fact_fantasy_teams.cap_exempt`. The contract still exempts nobody.*
- **Dead money (#96) needs no special case.** `capmath` prices only Cut players on Guaranteed contracts, and `Minor` is not guaranteed. *The ledger's own `cap_hit` column, which nothing reads and #97 replaces, shows 0 on a `Minor` draft row.* *Built 2026-10-31 (#251): the ledger's `cap_hit` column is dropped; a player's charge is `fact_fantasy_teams.cap_hit`.*
- **Build work, in one issue under #70** *(#113, built 2026-10-03)*:
  - the `01b` seed row;
  - `02d` contract sourcing with the eligibility-aware fallback, where `Minor` writes a NULL `contract_year`;
  - tests;
  - a `cap-ledger-auditor` review.
- **The drift check is an input to the #88 grill.** It files to `ops.review_check` once that table exists (ADR-0018). *Settled in [ADR-0008's amendment](0008-regression-testing-standard.md#amendment-2026-10-03-publish-gate-post-run-checks-ci-88) (decision 9). It is a Review check with one Scoring Period of grace: a mismatch surfaces only if it is still there once the next period starts.*
- **The `contract_id` FK becomes a normal clean edge** once the row lands.
- **The `contract_year` rollover clock is still unbuilt** (noted in ADR-0010). Decision 3 defines when the clock starts, but nothing advances it yet.
- **ADR-0011's "Zero `Minor` contracts exist" stays in its body as the record of July's data.** The status line points readers here.
