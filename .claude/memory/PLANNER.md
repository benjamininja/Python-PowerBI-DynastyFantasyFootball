# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-25, about 13:25Z, session 644dfb87-f880-40ca-9c6f-6870bba3c855. Not compacted; not prepared, the day goes on. `main` stood at the merge of PR #943. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). Block: 101 lines, 13,946 bytes, against 300 and 18,000.

### Next (in order)

**First turn:** as `session-rules` says. Mod 0.16.0 of tools loads at an app start: look whether a start line this role sends at a reset claims the role, and say so on tools #443 (2026-12-25: not tried, Ben restarted all three managers himself). Every hand-over ends with the lines Ben types.

1. **PR #956, the two role files** (#633): dff-builder-manager starts its one document review; answer the findings once, it rules them. Then Ben's merge word by button in this chat, at the head; it covers the worktree `p633-role-files` and the branch. After the merge give Ben the new start line in full.
2. **PR #948** (`GOAL-RUN.md`): rule the findings of its document review when they come. Rule three old lines of `RESUME.md` too, 379, 1395 and 1465: a ticket or a no (#633 issuecomment-8043960992).
3. **Questions to Ben, by button, one at a time:**
   a. **The backlog, one pass:** its 21 tickets once, with advice per item (#918 issuecomment-8043277091). The list is made first.
   b. **One comment on #908,** keep or delete (issuecomment-8034135934): the reason is in the private record, never on GitHub.
4. **The planner's own work, in order:**
   a. **#868 and #559 into briefs** (#868 issuecomment-8066928749): the page with the lists and the rollover checklist is live by 2027-02-15, since Ben retires the Excel files with it. File the after-deadline copy of the choices (ADR-0025 decision 3) and the move of the decision date to `ops.choice_deadline`; look first whether one of them stands on #749 or #592. Then his go.
   b. **File three tickets,** each medium, `lane:etl`: F15, F14 and F17 of PR #928 (its issuecomment-8043795867), before the first real hand load. Reinvestment: bylaws 11.2 add a bought tier to the cap, the code subtracts it (`notebooks/etl_cap.py:114`, `02e` line 156, `_Measures.tmdl:241`; #864 issuecomment-7997771324); no team bought one. The age of each published table: no check gives it (#913); a Review check with a limit in days per table in `docs/data_model.yml`, named in the weekly digest.
   c. **#663's design pass** (held, its issuecomment-8004971749): the database half (`lane:etl`, high, it amends ADR-0026), then the page half (`lane:app`, medium). For Ben: who may read an item of an action, and whether the after-deadline copy (4a; #548 issuecomment-7104493151) comes first. Then #664: its split, its action in `ROLE_OWN_ACTIONS` (`tests/test_migrations_apply.py:1633`), and a body that knows #670, #675 and #682 are merged.
   d. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #677, #592 (its Change is rewritten: issuecomment-6903189486), #523, and #473 briefs 11 to 13, after brief 7's rows exist.
   e. **Re-scope #473 brief 4: next after a.** Ben asks for the in-house ranks again (#473 issuecomment-8067168244). No raw capture is left to compare (#558 issuecomment-7997687634), and draft PR #827 conflicts with `main`. Then the bar goes to Ben (issuecomment-7243906914). #522 and #523 wait on it; #523 must be live before the 2027 rookies can be rostered (its issuecomment-8037794818).
   f. **#559 and #553: bring the bodies up to date, then ask his go.** #559: #554 is closed, eligibility comes from `etl_minor_eligibility`, and ADR-0024's `Minor` note is missing. #553: the line is now `02d:1420`. Both are live by 2027-03-01.
   g. **#551 and #93 brief 5: one choice for Ben,** hand loads or a ledger from public snapshots. The brief (#93 issuecomment-6708639245) is out of date: one call, not 28, and `04t` and `02f` are retired. Its open point is answered: the live roster shows moves made after the lineup lock. His go is asked again (issuecomment-7240645334).
   h. **#429, the hand load:** steps in its issuecomment-8046100429. The two downloads of 2026-12-21 are on Ben's PC: search the folder that holds the repositories for `Fantrax-Transaction-History-*.crdownload`. They need the loader's names (`Fantrax-Transaction-History-<view>-20261221_0707.csv`) and a raw folder in the main checkout, which has none. Each load first needs a fresh roster reply (`04r`) and starts after that day's Daily Run.
   i. **#633 part 2, the planner's PR:** the six notes left move to `docs/reference/`, with F12, F15, F16 and F17 (its issuecomment-8040336136); dff-etl-manager gives the turn for `docs/data_model.yml`. Part 3 comes last; #895 follows.
   j. **#790,** once #789 is in: his go again (#789 issuecomment-8035215140), and the page's sentence on when a decision applies (#913 issuecomment-8035733607).
   k. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   l. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   m. **One view for Ben** of what is in work and held (#918), then persona and journey pages (#913 issuecomment-8039394141).
   n. **`02j` (nflverse) in `04p`'s Chain** (#848 issuecomment-7913128590): by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core.
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Read ticket by ticket on 2026-12-24, 21:00Z; the changes of 2026-12-25 are in. The order and its reasons: #884 issuecomment-8046088876.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #879 (PR #928 at `0f19dd0`: a fresh reviewer for N1, then Ben's word); #558 brief 2 (PR #938: the fix for N1 and N3 is pushed at `281e9c8`; no date holds it any more, Ben's word merges it); #947 (PR #952) | #953 (Ben's go; the run on the store needs his word), then #954; #521 (Ben's go of 2026-11-12; he runs the migrate workflow) | After PR #928: #857 (Ben's go); on `run_pipeline.py`, one at a time: #909, #789 (Ben's go; with PR #901), #558 brief 5, #683, #719 with #720 (Ben's go); #558 brief 3. #484 (after #909). #790 (4j). #391 after that chain, then #392 to #395 and #906 (held until #392). #522, #523 (4e). #551, #93 (4g). #559, #553, #566 (before 2027-03-01). #396 (February), #403 (July). Held: #111 (after #523 and #789), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473). No order yet: #116, #407, #430, #454 (the planner's C1 brief), #463, #475, #476, #491, #676 |
| app | #945 (PR #949), #942 (PR #950), #935 (PR #951) | One at a time: #944, #946, #924, then #485 (goes given) | PR #901 (#788) with #789, after a new security read. #868 (4a). #663 (held, 4c), then #664, #665. #682 (a save needs an open window: the re-sign window of 2027-28, #913 issuecomment-8042820447). #869 (the folder move, after March 1). #398 (the #407 grill). #875 (February). #477 (held) |
| docs | none | #633 part 2 (4i) | #864 (Ben takes it up) |
| general | PR #948; PR #956 (1) | none | #814 (held on tools #366: restate it and name its five Featured again; until then no dynasty session writes a board). #673 (4l). #746. Standing: #237, #452, #564, #884, #913, #918 |

Backlog: 21 tickets by label, and PR #563 with #556. The maps #151 and #162 have no open child; closing a map is Ben's.

### Waiting

**On Ben, by hand:** the league notice about the bot's downtime; PR #865 to SpunkyLlama (4l); the store's team-name list, before the shadow load (#429 issuecomment-8046100429).

**On others.** dff-builder-manager: the document reviews of PR #956 and PR #948. All three managers were restarted by Ben on 2026-12-25, about 12:46Z.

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
| 2027-02-01 | Will #868's page with the checklist be live by 2027-02-15? If not, the question of a file for the 2027 rollover goes back to Ben. |
| February 2027 | #875, the bot's host, by button; #396; #93's dead-man's switch. |
| Before 2027-03-01 | #558, #559 and #553 are live. From that day a rollover needs the hand load (#557 issuecomment-7997688675). |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | #749. The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| Before any baseball build | The #678 grill. |
| With Ben, no date | The #407 grill (point-in-time injury); #864 (bylaws and money). |

### Decided since the last merged state PR

Since PR #852 (2026-12-23).

Ben's:

- 2026-12-25: the trade page is `GM Desk: Trade-Bud` (#944 issuecomment-8066708740); PR #938 waits for no date (its issuecomment-8066720328); go for #485 (issuecomment-8066776413) and for #719 with #720 (issuecomment-8066776307); the plan for the role files (PR #956); #868: every signed-in owner sees the lists, a commissioner's reach is the league, the Excel files retire with the page (issuecomment-8066928749); the three hand-kept rookie sources leave (#590 issuecomment-8067162750).
- 2026-12-24, the app: GM Desk is the front page now, only the folder move waits (#869 issuecomment-8042829588); the link to it (issuecomment-8039790234); he is told when all is in the app (issuecomment-8042908990); "Salaries" (#927 issuecomment-8042832310); no January 8 date for its pages (#682 issuecomment-8034899717); #924's six answers and the go (its issuecomment-8042948336, issuecomment-8043107444, issuecomment-8043234242); the dead money list shows two seasons (PR #905 issuecomment-8033471594).
- 2026-12-24, the pipeline: rosters and cap run daily again (#926); a hand load's typed time is Central (PR #928 issuecomment-8038479575); after March 1 the last 2026-27 list decides on a `Minor` until a new one exists (PR #938 issuecomment-8043276371).
- 2026-12-24, the sessions: the accuracy pass is made at night (tools #427 issuecomment-8044727734); each session resets those under it (issuecomment-8033305564); a hand-over ends with the lines he types (tools #404 issuecomment-8039155310); his merge word for a role's own PR covers its clean-up (tools #436 issuecomment-8038686872); `GOAL-RUN.md` is trimmed now (#633 issuecomment-8044778013); the backlog is curated (#918 issuecomment-8043277091); three old branches and worktrees go (#237 issuecomment-8037528762).
- 2026-12-23: four lanes and three new managers (#884 issuecomment-7994882600); the notes move to `docs/reference/` (#633 issuecomment-7996499921); next season's room on the trade page (#279 issuecomment-7996500741); no deferrals on the team page (#867 issuecomment-7997771235); the dead-man's switch waits for February (#93 issuecomment-7994210618); one go for #879, #413, #867 and #788 (#884 issuecomment-7997219948), one for #558 briefs 2 to 5 (issuecomment-7997771251).

The planner's:

- 2026-12-25: #868's questions 1, 3, 6 and 7 (issuecomment-8066928749); #953 and #954 filed, #590 closed.

- 2026-12-24: #944 settles what #869 left open; N1 and N3 of PR #938 (its issuecomment-8044794113); three points for the general manager (#884 issuecomment-8045324747); the order of every lane (issuecomment-8046088876); #947 by the label `POST`; #428, #552 and #927 closed; `held` taken off #463 and #491.
- An app ticket is done when the live page shows it (#913 issuecomment-8041021408); the launch needs no re-sign deadline (issuecomment-8042820447). #932 matches a drafted season on the division's name; #393 takes a slot's first owner from Fantrax (issuecomment-8040013456), #395 the division ids (issuecomment-8040013213); a profile's trade line is ranked on pieces (#924 issuecomment-8043107444).
- PR #928 is no breach (its issuecomment-8043795867). #633 ruled twice (issuecomment-8037796254, issuecomment-8039051542). #906 is low and held until #392 (issuecomment-8033351496). PR #902: a slug's owner is matched on the stored `gsis_id` (issuecomment-8034326496). Pull notices go to dff-builder-manager alone (#884 issuecomment-8034008525).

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
