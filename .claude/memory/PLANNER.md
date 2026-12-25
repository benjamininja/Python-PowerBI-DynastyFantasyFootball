# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-25, about 15:00Z, session 806ff507-fe51-49d9-90bb-81d753927f48. Not compacted; **prepared for a clear**, past 300,000 tokens. The day goes on. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). Block: 96 lines, about 13,200 bytes, against 300 and 18,000. Read list: about 28,000 bytes on 2026-12-24, not counted again. No background command runs.

### Next (in order)

**First turn:** as `session-rules` says. **Ben's yes of 2026-12-25 covers every reset of that day** ("Yes, all today (Recommended)"): any of the three managers, when it says it is prepared and has work left. Reset that day: dff-builder-manager at about 14:10Z, dff-etl-manager at about 14:47Z. At 14:50Z none of the three was prepared, so none was reset in this session's first turn. A sent start line claims no role in the owner-queue mod yet (tools #443 issuecomment-8068474970). Until that is fixed, a manager that was reset re-keys its own open queue entries by hand: tell dff-builder-manager with the next message to it. Before a reset, look for a background run that must finish, since the clear stops it (tools #427 issuecomment-8068486761). Every hand-over ends with the lines Ben types.

0. **Re-key the planner's own entry in the owner's queue** ("The Contracts page: click through the mock-up"): its `Session:` line names the session of Saved.
1. **The mock-up of the Contracts page (#960) is drawn; Ben's click-through is next.** The canvas is artifact `df8e5e43-dd39-4e32-83a0-01ec088fd0df` (https://claude.ai/artifact/Uc8TDW683sSYKTU7LMvnKG), version `1798210711-4379`, four boards, made from the Design type `bcd2878f-a88d-4094-a616-8e39d8a5fd8a`. The intent pass, its faults and what is not proven: issuecomment-8069302771. The question waits in the owner's queue. A change of Ben's is made on the canvas: read the board with `read_file`, edit all three page boards alike (`Main`, `Locked` and `Phone` are one page with another default phase). On his yes: post it on #960, rewrite #868 and #964 from the drawing, ask his go for both. Then the rest of the grill: the overview page with the gap analysis and #924, the seasons, #791's order, the three leagues.
2. **#968, Ben's go:** medium, tiered, F14 settled in its body. Needed before the first real hand load.
3. **Questions to Ben, by button, one at a time:**
   a. **The backlog, one pass:** its 21 tickets once, with advice per item (#918 issuecomment-8043277091). The list is made first.
   b. **One comment on #908,** keep or delete (issuecomment-8034135934): the reason is in the private record, never on GitHub.
4. **The planner's own work, in order:**
   a. **Three open faults** left by `RESUME.md`, each a ticket or a no (#633, dff-builder-manager's comment of 2026-12-25 on part 3): `check_pii.py` raises on a file outside the repository; `02d` sorts a drop before a claim of the same minute; `run_pipeline.py` does not check the names given to `--steps`.
   b. **File two tickets,** each medium, `lane:etl`. Reinvestment: bylaws 11.2 add a bought tier to the cap, the code subtracts it (`notebooks/etl_cap.py:114`, `02e` line 156, `_Measures.tmdl:241`; #864 issuecomment-7997771324); no team bought one. The age of each published table: no check gives it (#913); a Review check with a limit in days per table in `docs/data_model.yml`, named in the weekly digest.
   c. **#663's design pass** (held, its issuecomment-8004971749): the database half (`lane:etl`, high, it amends ADR-0026), then the page half (`lane:app`, medium). For Ben: who may read an item of an action, and whether the after-deadline copy (#962) comes first. Then #664: its split, its action in `ROLE_OWN_ACTIONS` (`tests/test_migrations_apply.py:1633`), and a body that knows #670, #675 and #682 are merged.
   d. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #677, #523, and #473 briefs 11 to 13, after brief 7's rows exist.
   e. **Re-scope #473 brief 4: next after b.** Ben asks for the in-house ranks again (#473 issuecomment-8067168244). No raw capture is left to compare (#558 issuecomment-7997687634), and draft PR #827 conflicts with `main`. Then the bar goes to Ben (issuecomment-7243906914). #522 and #523 wait on it; #523 must be live before the 2027 rookies can be rostered (its issuecomment-8037794818).
   f. **#553: bring the body up to date, then ask his go.** The line is now `02d:1420`. Live by 2027-03-01.
   g. **#551 and #93 brief 5: one choice for Ben,** hand loads or a ledger from public snapshots. The brief (#93 issuecomment-6708639245) is out of date: one call, not 28, and `04t` and `02f` are retired. Its open point is answered: the live roster shows moves made after the lineup lock. His go is asked again (issuecomment-7240645334).
   h. **#429, the hand load:** steps in its issuecomment-8046100429. The two downloads of 2026-12-21 are on Ben's PC: search the folder that holds the repositories for `Fantrax-Transaction-History-*.crdownload`. They need the loader's names (`Fantrax-Transaction-History-<view>-20261221_0707.csv`) and a raw folder in the main checkout, which has none. Each load first needs a fresh roster reply (`04r`) and starts after that day's Daily Run.
   i. **#633 part 2, the planner's PR:** the six notes left move to `docs/reference/`, with F12, F15, F16 and F17 (its issuecomment-8040336136); dff-etl-manager gives the turn for `docs/data_model.yml`. Part 3 is done (PR #969). In the same PR: the lines that still name `RESUME.md` (`dff-builder-manager.md` 38, 45, 84; the `mrp-dff-code-review` skill, 98); `CLAUDE.md` 133 and `CONTRIBUTING.md` 109, 172 on `--delete-branch`; `README.md` 17 to 18 and a dated note in ADR-0012, 0014 and 0025 on the trade page's address (PR #957 issuecomment-8068463641). #895 follows.
   j. **#790,** once #789 is in: his go again (#789 issuecomment-8035215140), and the page's sentence on when a decision applies (#913 issuecomment-8035733607).
   k. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   l. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   m. **One view for Ben** of what is in work and held (#918), then persona and journey pages (#913 issuecomment-8039394141).
   n. **`02j` (nflverse) in `04p`'s Chain** (#848 issuecomment-7913128590): by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core.
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Read ticket by ticket on 2026-12-24, 21:00Z; the changes of 2026-12-25 are in, to 15:00Z. The order and its reasons: #884 issuecomment-8046088876. The rollover split and Ben's go for it: #868 issuecomment-8068329272, issuecomment-8068753550.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #961 (PR #974 is open); #953 (PR #970 is merged; next Ben runs the script on the store); #558 brief 2 (PR #938 at `a4f43dd`: one re-check, then Ben's word) | #959 (Ben's go); #857 (Ben's go; its text needs PR #928 as merged); #954 after #953; #558 brief 3; #521 after #857 (Ben's go of 2026-11-12; he runs the migrate workflow), with #967 riding | #968 (Ben's go, 2). On `run_pipeline.py`, one at a time after #961: #909, #962 (go given; by 2027-01-20), #789 (go given; with PR #901), #558 brief 5, #683, #719 with #720 (Ben's go). #559 (go given; after #962), then #963 (go given; after #559 and #558 brief 4). #484 (after #909). #790 (4j). #391 after that chain, then #392 to #395 and #906 (held until #392). #522, #523 (4e). #551, #93 (4g). #553, #566 (before 2027-03-01). #592 (after #961 and #962). #965 (once #964 is live). #396 (February), #403 (July). Held: #111 (after #523 and #789), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473). No order yet: #116, #407, #430, #454 (the planner's C1 brief), #463, #475, #476, #491, #676 |
| app | #946 (PR #972); #955 (PR #973) | #485 (go given), after #946 | PR #901 (#788) with #789, after a new security read. #868 and #964 (rewritten after the mock-up, 1). #924 (held for #960). #966 (after #965). #663 (held, 4c), then #664, #665. #682 (a save needs an open window: the re-sign window of 2027-28, #913 issuecomment-8042820447). #869 (the folder move, after March 1). #398 (the #407 grill). #875 (February). #477 (held) |
| docs | none | #633 part 2 (4i) | #864 (Ben takes it up) |
| general | none (PR #971, the manager's state PR, is merged) | none | #814 (held on tools #366: restate it and name its five Featured again; until then no dynasty session writes a board). #673 (4l). #746. Standing: #237, #452, #564, #884, #913, #918 |

Backlog: 21 tickets by label, and PR #563 with #556. The maps #151 and #162 have no open child; closing a map is Ben's.

### Waiting

**On Ben, in the queue:** the click-through of the Contracts mock-up (#960).

**On Ben, by hand:** the league notice about the bot's downtime; PR #865 to SpunkyLlama (4l); the store's team-name list, before the shadow load (#429 issuecomment-8046100429).

**On others.** dff-etl-manager: Ben's merge word for PR #938, his run of #953's script, the start of #857. tools-builder-manager: Ben's word for tools PR #462, which the planner read with no breach (its issuecomment-8069161737). dff-app-manager: the PRs of #946 and #955.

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

- Ben: the decisions list keeps each choice and locks it at the deadline; a free agent claimed later says N/A (#868 issuecomment-8068329272).
- Ben: this role may reset any prepared manager on 2026-12-25 (by button in this chat).
- Ben: the go for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550).
- Ben, #960: one Contracts page with a team picker (issuecomment-8068917533); age and the position's salary range on a card, points later (issuecomment-8069011008); a mock-up first (issuecomment-8069025210).
- The planner: `02k` runs daily again, against its own ruling of that morning (#961); the ten alias rows of #953 stay (issuecomment-8067936172); the two points of PR #948 (issuecomment-8068345430); the third case of N3 on PR #938 is `1st` (#558).
- The planner: PR #957 was no breach (its issuecomment-8068463641); a hand load refuses a roster reply older than its download (#968); the ADR-0019 line on the last verdict is worded in #967.

## Reference

**Maps.** #69 storage: only #111 is open. #70 in-season flows: #93, #116 and #211 are open. #375 ETL flow and domains: the live working map. #557 rollover 2027: #553, #558 to #561, #566. #151 and #162: every child is closed. #680 baseball's first pages: backlog. Closed: #66, #71.

**Milestones.** 3 Stage C, 4 Stage D, 5 Tooling and upkeep, 6 Domains and step registry, 7 Review queue, 8 Owners' app, 9 Contracts and rollover, 10 Multi-sport, 11 Sources, 12 Baseline, 13 Fantrax exit, 14 Power BI, 15 Fixes and gaps. A new ticket gets one (#814 issuecomment-7259135428); one filed from a map is its sub-issue (issuecomment-7259565273).

**Labels.** `tier:low`, `tier:medium`, `tier:high`, `tier:none`; `lane:etl`, `lane:app`, `lane:docs`, `lane:general`; `held`, `backlog`, `owner-led`, `wayfinder:*`. No `tier:haiku` label exists.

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
