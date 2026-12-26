# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-26, 15:35Z, session 0728455a-7d58-4144-b6ff-71b7bde6ddef. Not compacted; **prepared for a clear** at the size limit. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). Block: 106 lines and 17737 bytes, against 300 and 18,000; the read list about 38 KB. No background command runs. **Accuracy:** the open PRs, the three managers' chats and the `waits:planner` tickets were read at 15:30Z; the lane board's waiting column was not re-read ticket by ticket.

### Next (in order)

**Resets:** dff-app-manager was reset by this planner at 15:30Z, from its prepared state `19ad333`; look once that it runs. dff-etl-manager was reset at 15:03Z and is at work. dff-docs-manager is near its limit and was not prepared at 15:30Z: it holds PR #1010's merge question. Its next reset uses the start line of `dff-lane-manager.md`. Look at the chat (`list_events`), not at Saved alone.

1. **First, in this order:**
   a. **PR #1010** (`aefef44`, worktree `p884-docs-first`), the role files for "Docs manager first": reviewed, two advisories, nothing blocking (its issuecomment-8096271641). F1 is right (the docs bullet leaves out that a new lane needs Ben's yes): put it in the next role-file PR, 4g, and not here, since a new head ends the merge question. The other half, PR #1013, is merged. After the merge: the closeout.
   b. **#551, three questions to Ben by button, one at a time:** picks, the empty table, and the go for briefs 2 to 5 (its issuecomment-8096052455). His first answer and his idea of free agency as a team, checked, are in issuecomment-8096524209. Then: rewrite briefs 2 and 3 as it says, write brief 1, the decision record, as the planner's own PR, `waits:planner` off.
   c. **To Ben by button:** whether the labels `lane:general` and `backlog`, on no open ticket now, are deleted (#884 issuecomment-8096031844).
   d. **#1006** is one low script for Ben's PC now; it has his go. Once its PR is merged, his one-time login step goes in the queue, by this planner's hand: the text is its issuecomment-8096540609, and the folder of the two files is asked first (he named an address that did not come through).
   e. **#1004** (medium, after #963) has no go: ask once #963 is near.
2. **The overview page** is #999 (high, two PRs, no go). **Next:** its two briefs, once #868's PR 1b-2 is merged; the drawing is Ben's private canvas "GM Desk overview page mock-up". #998 goes first, in two PRs: the backend half is PR #1011 (brief: its issuecomment-8095950033; the names it fixes are #999's too); the page half's brief is owed when #868's 1c is near its merge.
3. **Nothing else is open in the grill of #960:** the third season waits for #560, and the three leagues follow ADR-0026 decision 8.
4. **The planner's own work, in order:**
   a. **#663's design pass** (held, its issuecomment-8004971749): the database half (`lane:etl`, high, it amends ADR-0026), then the page half (`lane:app`, medium). For Ben: who may read an item of an action, and whether the after-deadline copy (#962) comes first. Then #664: its split, its action in `ROLE_OWN_ACTIONS` (`tests/test_migrations_apply.py:1633`), and a body that knows #670, #675 and #682 are merged.
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #677, #523, and #473 briefs 11 to 13, after brief 7's rows exist.
   c. **Re-scope #473 brief 4: next.** The facts are on the ticket (its issuecomment-8094676283): it can be proved from published tables. Open there what the brief leans on, then write it. Ben asks for the in-house ranks again (#473 issuecomment-8067168244). The bar goes to Ben after it (issuecomment-7243906914). #522 and #523 wait on it; #523 must be live before the 2027 rookies can be rostered (its issuecomment-8037794818).
   d. **#93** keeps only its brief 4 (February) and `--reclose`, which goes with the Drift sweep of #116.
   e. **The shared standard** is in force (tools `docs/work-standard.md`, tools #487). Dynasty's ten milestones are set and read back; the way back is #918 issuecomment-8095345556. The labels are done (`backlog` and `wayfinder:task`, #884 issuecomment-8096031844), but for the two deletions of 1b. Left is the board, which waits for tools #366. No `held` comes off a ticket that waits for another one or for its turn on a file until the dispatch rules read those. Claims: an assignee is always a person; sessions assign nobody.
   f. **#429, the first hand load,** goes through #1006, on Ben's PC. The two downloads of 2026-12-21 parse; three team names need Ben's team id. They still have their unfinished-download names. #551's switch stands on the load. F4 of #879 (should a load survive a held Chain) goes to Ben with the decision of i.
   g. **#633 part 2, the planner's PR:** the six notes left move to `docs/reference/`, with F12, F15, F16 and F17 (its issuecomment-8040336136); dff-etl-manager gives the turn for `docs/data_model.yml`. Part 3 is done (PR #969). In the same PR: a line in `notebooks/README.md` for a Windows PC that blocks `run.ps1` (#976, which closes with it); the section names that role files take from `session-rules`, whose text moved to its `references/` files on 2026-12-25 (tools PR #466): `stage-builder.md` 13, 27, 29, 34 name a builder's rules, now in `references/builder.md`. The skill itself already sends a builder there, so no dispatch waits for this; the three stale texts of #559 issuecomment-8095090045; the hand scripts in `CONTRIBUTING.md` 57 and 283 to 322 (#1005 is in; #1006 adds its command); the copies of shared text that tools #212 and PR #480 make needless; `CLAUDE.md` 133 and `CONTRIBUTING.md` 109, 178 on `--delete-branch`; `CLAUDE.md` 155 and `CONTRIBUTING.md` 327 to 328, which name `04a` as a scraper (PR #993); `README.md` 17 to 18 and a dated note in ADR-0012, 0014 and 0025 on the trade page's address (PR #957 issuecomment-8068463641). #895 follows. #1007 and #1009 are merged, so it can open. `GOAL-RUN.md`'s copies of the shared `references/lanes.md` can go too, but for the two points of tools PR #480 issuecomment-8094400878.
   h. **#790,** once #789 is in: his go again (#789 issuecomment-8035215140), and the page's sentence on when a decision applies (#913 issuecomment-8035733607).
   i. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918), then persona and journey pages (#913 issuecomment-8039394141).
   l. **`02j` (nflverse) in `04p`'s Chain** (#848 issuecomment-7913128590): by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core.
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Three lanes, no fallback (Ben, 2026-12-26). Read ticket by ticket on 2026-12-24, 21:00Z; the changes since are in, to 2026-12-26, 14:45Z. The order and its reasons: #884 issuecomment-8046088876, with the additions of issuecomment-8070080540, issuecomment-8092449588 and issuecomment-8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #953 and #559's publish (Ben's three starts, in his queue); #988 (merged; open until a daily run publishes `nflverse`) | #1006 (low, on his go), #1012 (low, F2 of PR #1008); **#962, next on `run_pipeline.py`** (go given; by 2027-01-20; heavy); #559 PR 2 after #962 (PR 1 is merged, `20f4792`); #558 brief 3; #980 (in its turn on `docs/data_model.yml`); #954 after #953; #521 (Ben's go of 2026-11-12; he runs the migrate workflow), with #967 riding | On `run_pipeline.py`, one at a time after #962: #789 (go given; with PR #901), #558 brief 5, #683 with #978, #719 with #720 (Ben's go), #981 (go given), then #996 (what PR #993 leaves in the runner; no go yet; the six advisories of PR #993 ride there). #559 (go given; after #962), then #963 (go given; after #559 and #558 brief 4). #484, with #997 riding (low). #790 (4h). #391 after that chain, then #392 to #395 and #906 (held until #392). #522, #523 (4c). #551 (scoped, 1b), #93 (February). #553 (go given 2026-12-26; after #559; before 2027-03-01), #1004 (after #963; no go), #566 (before 2027-03-01). #592 (after #962; before 2027-03-01, since it now takes the season's last day too; no go yet). #965 (once #964 is live). #396 (February), #403 (July). Held: #111 (after #523 and #789), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473). No order yet: #116, #407, #430, #454 (the planner's C1 brief), #463, #475, #476, #491, #676 |
| app | #998's backend half (PR #1011, Green, Ben's merge word is next); #868's brief 1b-1 (PR #1014, two review passes next) | #868: then 1b-2, 1c and 2 (issuecomment-8093024527; to 1c by 2027-01-24; 2 waits for Ben's look at the live page), then #998's page half, then #964 (go given; after #559 PR 2; live by 2027-02-15). PR #901 (#788) with #789, after a new security read. #999 (2; after #998, gives way to #964). #966 (after #965). #663 (held, 4a), then #664, #665. #682, and its parent #548 (a save needs an open window: the re-sign window of 2027-28, #913 issuecomment-8042820447). #869 (the folder move, after March 1). #398 (the #407 grill). #875 (February), and after it the look at #485's boards in Discord (PR #982 is merged, `2a9ad56`). #477 (held) |
| docs | PR #1010 (1a) | #633 part 2 (4g), then #895 | #864 (Ben takes it up). #814 (held on tools #366: restate it and name its five Featured again; until then no dynasty session writes a board). #673 (4j). #746. #976 (4g). Standing: #237, #564, #884, #913, #918 |

Parked: 10 tickets, `held` since 2026-12-26, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket. The maps #151 and #162 have no open child; closing a map is Ben's.

### Waiting

**On Ben, in the queue:** dff-etl-manager's action "Start the three owner steps from the GitHub button" (#953, #559). None of this planner's.

**On Ben, by hand:** the league notice about the bot's downtime; PR #865 to SpunkyLlama (4j); the store's team-name list, before the shadow load (#429 issuecomment-8046100429).

**On others.** The Tools planner takes this planner's three answers (tools #212 issuecomment-8094400203, #486 issuecomment-8094400570, PR #480 issuecomment-8094400878) to Ben.

### Peers

Send to the `local_...` id; a clear keeps it.

- dff-docs-manager (docs, and the shared jobs; until 2026-12-26 dff-builder-manager): local_fd87506e-7690-4e1f-ae83-0d6c84f5b025.
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0.
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc.
- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03.
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4.
- tools-owner-queue-manager: local_cebbdac0-e37f-4974-91ef-046c7178ad30.
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a.
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a.

### Reads and checks due

| When | What |
|---|---|
| Now, with Ben | The #561 grill (the 2027-28 ledger's new events): #393 needs its draft date (issuecomment-8040013249). |
| The next sweep | The times in the table of checks (#884 issuecomment-8045324747). |
| January 2027, after the regular season | Does DraftSharks still serve the rest-of-season and redraft boards? If one is gone: #413 issuecomment-8004970911. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| By 2027-01-31 | #558 brief 5 is on `main`: Fantrax can renew the league on any day in February. |
| 2027-02-01 | Will #964, the page's locked decisions and next season, be live by 2027-02-15? If not, the question of a file for the 2027 rollover goes back to Ben. |
| February 2027 | #875, the bot's host, by button; #396; #93's dead-man's switch. |
| 2027-01-20, 2027-01-31 | Is #962, then #559, on `main`? The page waits for both. |
| 2027-02-15 | Has one load gone through by #1006's command? The rollover needs one on or after 2027-03-01. |
| Before 2027-03-01 | #558, #963, #968 and #553 are live. From that day a rollover needs the hand load (#557 issuecomment-7997688675). |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | #749. The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| Before any baseball build | The #678 grill. |
| With Ben, no date | The #407 grill (point-in-time injury); #864 (bylaws and money). |

### Decided since the last merged state PR

Since PR #958 (2026-12-25).

- Ben, 2026-12-26, 15:20Z: the monthly hand load runs on his PC by one command, not from a button (#1006 issuecomment-8096434823; #746 issuecomment-8096439292); a player who changes teams overnight reads as an inferred trade, and no Dead Money until it is settled (#551 issuecomment-8096524209). PR #1008 and PR #1013 merged on his word.
- The planner, 2026-12-26, 15:20Z: PR #1008 is no breach (its issuecomment-8096166303).
- Ben, 2026-12-26, 15:00Z: "Docs manager first" for what no lane covers (tools #487 issuecomment-8096013073); #998 is split and its backend half goes now (its issuecomment-8095380368); PR #1009 and PR #1007 merged on his word.
- The planner, 2026-12-26, 15:00Z: #998's names and backend brief (its issuecomment-8095950033); #551's shadow stands outside every Chain, and the ledger's source column is a ticket at the switch (its issuecomment-8096052455).
- Ben, 2026-12-26, 14:30Z and after: the general lane ends, and docs and etl split what it held (#884 issuecomment-8095387734, issuecomment-8095561403; "Fold it in" is replaced); #953 and #559 run from a GitHub button (#429 issuecomment-8095494122); dynasty's ten milestones (#884 issuecomment-8095232565).
- Ben, 2026-12-26, afternoon: a player on no roster on March 1 is a plain free agent, and #553's go, at its turn (its issuecomment-8094993930; the bylaws line on #116 issuecomment-8094994450); the ledger's moves come from the daily roster, in shadow first, and a hand download replaces them, so the Change Poll is dropped (#551 issuecomment-8095079565, #93 issuecomment-8095080095); the go for #551's scoping session only (issuecomment-8095112393).
- Ben, 2026-12-26, later: the trade tool opens on contract players only, and the go for #998 (its issuecomment-8094334472); the plan comment on #908 stays (its issuecomment-8094592005); this repository's draft advisory is closed, unpublished.
- The planner, 2026-12-26, later: a hand load compares the roster reply with the newer download (#968 issuecomment-8094353651, merged in PR #1002); PR #995 is no breach (its issuecomment-8094074848).
- Ben, 2026-12-26: the overview mock-up as drawn (#960 issuecomment-8093656283); the backlog list, whole (#918 issuecomment-8093349565); `GOAL-RUN.md` gives two sections to `GOAL-RUN-MERGE.md`, and the merge wait gets a sentence (#633 issuecomment-8093609253); the go for #620 (its issuecomment-8093620329); `check_pii.py` fails an outside file it cannot scan (#984 issuecomment-8092579598); the four answers on the overview page (#960 issuecomment-8092661369, 8092712624, 8092759630, 8092805071).
- The planner, 2026-12-26: the merge wait stands as written, with no script (#884 issuecomment-8093189240); `04s` and `04v` stay out of the scheduled run (PR #993 issuecomment-8093188841); #988 goes first on `run_pipeline.py` (#884 issuecomment-8092449588); #868's seven questions, its five PRs and their tiers (its issuecomment-8093024527); #592 takes `final_period_end` too, or every kept free agent reads as due from 2027-03-01 (its body).
- Ben, the goes: #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550); #868 and #964 (#868 issuecomment-8069683894); #968 (its issuecomment-8069462040); #980 and #981 (issuecomment-8070080513, issuecomment-8070080508).
- Ben, the Contracts page (#960): the mock-up is the design, with players in `dim_position`'s order (issuecomment-8069475319); one page with a team picker (issuecomment-8068917533); age and the position's salary range on a card (issuecomment-8069011008).
- Ben: the decisions list keeps each choice and locks it at the deadline; a free agent claimed later says N/A (#868 issuecomment-8068329272).
- Ben: the bot's boards keep the league's positions, ordered by DraftSharks' overall rank (PR #982 issuecomment-8070215440).
- Ben: local scripts are allowed on his PC (#976 issuecomment-8069514522).
- The planner: `02k` runs daily again (#961); F1 of PR #974, way (a) (its issuecomment-8070093974); the ten alias rows of #953 stay (issuecomment-8067936172); the two points of PR #948 (issuecomment-8068345430); the third case of N3 on PR #938 is `1st` (#558); a hand load refuses a roster reply older than its download (#968); the ADR-0019 line is worded in #967.
- The planner: #868 is high, in two PRs; #959 is heavy; #975 is low; the three faults of #633 are #977 to #979.

## Reference

**Maps.** #69 storage: only #111 is open. #70 in-season flows: #93 and #116 are open. #375 ETL flow and domains: the live working map. #557 rollover 2027: #553, #558 to #561, #566, #1004. #151 and #162: every child is closed. #680 baseball's first pages: backlog. Closed: #66, #71.

**Milestones** (what each covers and when it is done stand in its description). 4 The data refreshes itself and says when it is wrong, 5 Upkeep, 6 One list of steps, named by domain, 7 Owners and the commissioner act in GM Desk, 8 An owner sees team, contracts and cap in one place, 9 Season 2027-28 opens right (due 2027-03-01), 10 Three leagues, one sign-in, 11 Every source may be used, and is checked, 12 Our own projections beat a simple guess, 13 Off the Fantrax pages. Each open ticket has exactly one, set at filing with tier and lane.

**Labels.** `tier:low`, `tier:medium`, `tier:high`, `tier:none`; `lane:etl`, `lane:app`, `lane:docs` (`lane:general` and `backlog` stand on no open ticket, 1b); `held`, `owner-led`, `waits:planner` (made 2026-12-26), `wayfinder:*` (only on a map and the tickets under it). No `tier:haiku` label exists.

**Standing facts.**

- The Tools planner plans the owner-queue mod (tools #137 issuecomment-7132677793).
- Reddit is human-only (#452). The other sources: `docs/DATA-USE.md`, `docs/SOURCES.md`.
- **A hold says what breaks without it** (Ben, 2026-12-24; #633 issuecomment-8046350916). A date or a "waits for" with no named harm is not written.
- Advisory detail goes on no public ticket, state file or commit message while the advisory is a draft; the public record is a pointer.
- A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`.
- A merged branch behind its PR's head goes by `closeout.py`; a typed delete is refused until tools #215. The git guard reads a command's text, so a search for text that looks like a git command goes through the search tool.
- A body file for GitHub is LF. A command written for Ben is run against the real files first.
- The run tests of `scripts/run_pipeline.py` need a git repository with a commit: the gsis put-back reads git's `HEAD`.
- 2027-28 starts on 2027-03-01.

**The start line** stands in the role file.
