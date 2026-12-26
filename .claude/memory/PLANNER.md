# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-26, 13:03Z, session 8862b753-5c19-481b-bd99-1be4b2280ea0. Not compacted; **prepared for a clear** at the size limit. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). Block: about 95 lines and 13,700 bytes, against 300 and 18,000. No background command runs. **Accuracy:** the open PRs, the issue list and the managers' Saved lines were read between 12:45Z and 13:05Z; the rest of the block on 2026-12-25, 17:08Z.

### Next (in order)

**Resets of 2026-12-26:** all three in the morning, and dff-etl-manager again at about 13:05Z. dff-builder-manager and dff-app-manager said at work at 13:00Z. Reset only one whose Saved says that it is prepared.

1. **The overview page** is #999 (high, two PRs, no go), on Ben's answer of 2026-12-26 (#960 issuecomment-8093656283); #924 is closed into it. **Next:** its two briefs, once #868's PR 1b-2 is merged; the drawing is Ben's private canvas "GM Desk overview page mock-up". The filter for the trade tool is #998 (medium), which goes first. **Ask Ben by button:** the state it opens on (advice: contract players only), then its go.
2. **Nothing else is open in the grill of #960:** the third season waits for #560, and the three leagues follow ADR-0026 decision 8.
3. **Questions to Ben, by button, one at a time:**
   a. **One comment on #908,** keep or delete (issuecomment-8034135934): the reason is in the private record, never on GitHub.
4. **The planner's own work, in order:**
   a. **#663's design pass** (held, its issuecomment-8004971749): the database half (`lane:etl`, high, it amends ADR-0026), then the page half (`lane:app`, medium). For Ben: who may read an item of an action, and whether the after-deadline copy (#962) comes first. Then #664: its split, its action in `ROLE_OWN_ACTIONS` (`tests/test_migrations_apply.py:1633`), and a body that knows #670, #675 and #682 are merged.
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #677, #523, and #473 briefs 11 to 13, after brief 7's rows exist.
   c. **Re-scope #473 brief 4: next.** Ben asks for the in-house ranks again (#473 issuecomment-8067168244). No raw capture is left to compare (#558 issuecomment-7997687634), and draft PR #827 conflicts with `main`. Then the bar goes to Ben (issuecomment-7243906914). #522 and #523 wait on it; #523 must be live before the 2027 rookies can be rostered (its issuecomment-8037794818).
   d. **#553: bring the body up to date, then ask his go.** The line is `02d:1594` at `70b1adb`. Live by 2027-03-01.
   e. **#551 and #93 brief 5: one choice for Ben,** hand loads or a ledger from public snapshots. The brief (#93 issuecomment-6708639245) is out of date: one call, not 28, and `04t` and `02f` are retired. Its open point is answered: the live roster shows moves made after the lineup lock. His go is asked again (issuecomment-7240645334).
   f. **#429, the hand load:** steps in its issuecomment-8046100429. The two downloads of 2026-12-21 are on Ben's PC: search the folder that holds the repositories for `Fantrax-Transaction-History-*.crdownload`. They need the loader's names (`Fantrax-Transaction-History-<view>-20261221_0707.csv`) and a raw folder in the main checkout, which has none. Each load first needs a fresh roster reply (`04r`) and starts after that day's Daily Run.
   g. **#633 part 2, the planner's PR:** the six notes left move to `docs/reference/`, with F12, F15, F16 and F17 (its issuecomment-8040336136); dff-etl-manager gives the turn for `docs/data_model.yml`. Part 3 is done (PR #969). In the same PR: a line in `notebooks/README.md` for a Windows PC that blocks `run.ps1` (#976, which closes with it); the section names that role files take from `session-rules`, whose text moved to its `references/` files on 2026-12-25 (tools PR #466): `stage-builder.md` 13, 27, 29, 34 name a builder's rules, now in `references/builder.md`. The skill itself already sends a builder there, so no dispatch waits for this; the lines that still name `RESUME.md` (`dff-builder-manager.md` 38, 45, 84; the `mrp-dff-code-review` skill, 98); `CLAUDE.md` 133 and `CONTRIBUTING.md` 109, 178 on `--delete-branch`; `CLAUDE.md` 155 and `CONTRIBUTING.md` 327 to 328, which name `04a` as a scraper (PR #993); `README.md` 17 to 18 and a dated note in ADR-0012, 0014 and 0025 on the trade page's address (PR #957 issuecomment-8068463641). #895 follows. The general manager's own PR on #633 (`GOAL-RUN-MERGE.md`, issuecomment-8093609253) comes first; both name `GOAL-RUN.md` sections.
   h. **#790,** once #789 is in: his go again (#789 issuecomment-8035215140), and the page's sentence on when a decision applies (#913 issuecomment-8035733607).
   i. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918), then persona and journey pages (#913 issuecomment-8039394141).
   l. **`02j` (nflverse) in `04p`'s Chain** (#848 issuecomment-7913128590): by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core.
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Read ticket by ticket on 2026-12-24, 21:00Z; the changes since are in, to 2026-12-26, 12:38Z. The order and its reasons: #884 issuecomment-8046088876, with the additions of issuecomment-8070080540, issuecomment-8092449588 and issuecomment-8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #988 (PR #991 is merged, the ticket is open); #857 (PR #993; the planner's read is no breach, issuecomment-8093188841; it merges on Ben's word); #909 (PR #994, Green, waits for Ben's merge word); #953 (Ben runs the script) | #558 brief 3; #968 (behind the January dates, before 2027-03-01); #980 (in its turn on `docs/data_model.yml`); #954 after #953; #521 after #857 (Ben's go of 2026-11-12; he runs the migrate workflow), with #967 riding | On `run_pipeline.py`, one at a time after #909: #962 (go given; by 2027-01-20), #789 (go given; with PR #901), #558 brief 5, #683 with #978, #719 with #720 (Ben's go), #981 (go given), then #996 (what PR #993 leaves in the runner; no go yet; the six advisories of PR #993 ride there). #559 (go given; after #962), then #963 (go given; after #559 and #558 brief 4). #484 (after #909), with #997 riding (low). #790 (4h). #391 after that chain, then #392 to #395 and #906 (held until #392). #522, #523 (4c). #551, #93 (4e). #553, #566 (before 2027-03-01). #592 (after #962; before 2027-03-01, since it now takes the season's last day too; no go yet). #965 (once #964 is live). #396 (February), #403 (July). Held: #111 (after #523 and #789), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473). No order yet: #116, #407, #430, #454 (the planner's C1 brief), #463, #475, #476, #491, #676 |
| app | #868 brief 1a (builder `a868-router`, PR #995) | #868's briefs 1b-1, 1b-2, 1c, then 2 (issuecomment-8093024527; 1a to 1c by 2027-01-24; 2 waits for Ben's look at the live page), then #964 (go given; after #559 PR 2; live by 2027-02-15). PR #901 (#788) with #789, after a new security read. #998, then #999 (1; #999 after #868, gives way to #964). #966 (after #965). #663 (held, 4a), then #664, #665. #682, and its parent #548 (a save needs an open window: the re-sign window of 2027-28, #913 issuecomment-8042820447). #869 (the folder move, after March 1). #398 (the #407 grill). #875 (February), and after it the look at #485's boards in Discord (PR #982 is merged, `2a9ad56`). #477 (held) |
| docs | none | #633 part 2 (4g) | #864 (Ben takes it up) |
| general | #620 (go given, issuecomment-8093620329) and the manager's own PR on #633 (issuecomment-8093609253), both sent to dff-builder-manager | #895, after #633 part 2 | #814 (held on tools #366: restate it and name its five Featured again; until then no dynasty session writes a board). #673 (4j). #746. #976 (4g). Standing: #237, #452, #564, #884, #913, #918 |

Backlog: 10 tickets by label, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket. The maps #151 and #162 have no open child; closing a map is Ben's.

### Waiting

**On Ben, in the queue:** nothing of this planner's. dff-etl-manager's action for #953 stands there. In dff-etl-manager's chat: the merge words for PR #993 and PR #994.

**On Ben, by hand:** the league notice about the bot's downtime; PR #865 to SpunkyLlama (4j); the store's team-name list, before the shadow load (#429 issuecomment-8046100429).

**On others.** dff-builder-manager: #620 and its own PR on #633 (sent 2026-12-26). It removes the ticked entry on #959's scratch file.

### Peers

Send to the `local_...` id; a clear keeps it.

- dff-builder-manager (general and docs): local_fd87506e-7690-4e1f-ae83-0d6c84f5b025.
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
| When tools #401's PR merges | Dynasty's lane text moves onto the shared text (#884). |
| January 2027, after the regular season | Does DraftSharks still serve the rest-of-season and redraft boards? If one is gone: #413 issuecomment-8004970911. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| By 2027-01-31 | #558 brief 5 is on `main`: Fantrax can renew the league on any day in February. |
| 2027-02-01 | Will #964, the page's locked decisions and next season, be live by 2027-02-15? If not, the question of a file for the 2027 rollover goes back to Ben. |
| February 2027 | #875, the bot's host, by button; #396; #93's dead-man's switch. |
| 2027-01-20, 2027-01-31 | Is #962, then #559, on `main`? The page waits for both. |
| Before 2027-03-01 | #558, #963, #968 and #553 are live. From that day a rollover needs the hand load (#557 issuecomment-7997688675). |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | #749. The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| Before any baseball build | The #678 grill. |
| With Ben, no date | The #407 grill (point-in-time injury); #864 (bylaws and money). |

### Decided since the last merged state PR

Since PR #958 (2026-12-25).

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

**Maps.** #69 storage: only #111 is open. #70 in-season flows: #93, #116 and #211 are open. #375 ETL flow and domains: the live working map. #557 rollover 2027: #553, #558 to #561, #566. #151 and #162: every child is closed. #680 baseball's first pages: backlog. Closed: #66, #71.

**Milestones.** 3 Stage C, 4 Stage D, 5 Tooling and upkeep, 6 Domains and step registry, 7 Review queue, 8 Owners' app, 9 Contracts and rollover, 10 Multi-sport, 11 Sources, 12 Baseline, 13 Fantrax exit, 14 Power BI, 15 Fixes and gaps. A new ticket gets one (#814 issuecomment-7259135428); one filed from a map is its sub-issue (issuecomment-7259565273).

**Labels.** `tier:low`, `tier:medium`, `tier:high`, `tier:none`; `lane:etl`, `lane:app`, `lane:docs`, `lane:general`; `held`, `backlog`, `owner-led`, `waits:planner` (made 2026-12-26), `wayfinder:*`. No `tier:haiku` label exists.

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
