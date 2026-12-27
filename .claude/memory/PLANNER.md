# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-27, 16:10Z, session 37d7868a-ec09-45f1-b73d-57de58165d8c. Not compacted; **prepared for a clear** at the 300K alarm: this planner clears itself, and **dff-docs-manager sends its start line** (`references/reset.md`, "A planner's own restart"). State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). The last accuracy pass was on 2026-12-26. No background command runs. Current block: 107 lines, 18112 bytes.

### Next (in order)

**The managers,** read at 15:58Z: none was prepared. dff-docs-manager had started after its reset; the other two were at work. A run's waiting deployments are read by `gh run view <id> --json status,jobs` (tools #233 issuecomment-8124002875). Before a reset read `references/reset.md`; look at the last 12 events, clear, and send the start line two minutes later, to the `local_...` id.

1. **First, in this order:**
   - **Answered 2026-12-27, 16:00Z, nothing left but new asks:** PR #1062 (F11), PR #1067 (no breach), PR #1070 (F3 and six readings), #558 brief 5 (four questions), tools PR #556. Look for `waits:planner` anew.
   - **#551, the plan Ben approved** (issuecomment-8124156137), still to do: the body (G1, G10, Done when); brief 5's new text (his go stands for it; the old one is not dispatched); the held ticket for the switch, with the two points of issuecomment-8124511534; the PR on ADR-0016 and `GLOSSARY.md`; one check on #1006 and one line on #770. The lines for briefs 3 and 4 are posted there.
   - **#559, one question for Ben, by button:** which day was the keep deadline of 2026? He says week 9 (it ended 2026-11-12). The record has 2026-11-19, the date he gave for #545, with a trade deadline of 2026-11-16; trades went on to 2026-11-26. It decides one player: an `FA` copy traded on 2026-11-19 at 18:15. Then #964's body, a line on #864, ADR-0024 (c), and a gap ticket: a choice made before the deadline follows a traded player, unlocked. #559's body is done.
   - **#1060:** rewrite the body for the two start times (issuecomment-8124155343).
   - **The queue:** take out this planner's two answered entries (#1060, #559) with the queue's command line; answers and Notes stand word for word in issuecomment-8124155343 and issuecomment-8124155741.
   - **dff-docs-manager's asks:** #1069 (issuecomment-8123961243): take its proposal, `personas.md` into #1053's body, the two lines of `docs/data_model.yml` into #980's, then tier, lane and milestone. #462's `Held:` line: the owner's confirmed runs alone, #454 is closed. #564 issuecomment-8124416233: Ben's line does not reach the `research` profile; an Action for `.claude/research.settings.json`, checked with tools-planner first. PR #1071 (one line, right) waits for Ben's word. Its pre-flight reads of #981 and #964 bring questions.
   - **The next Daily Run, two reads.** #1057: its counts per list decide on a ticket for the guess (issuecomment-8123109163, which also answers Ben's `Note:`). #1045: if a match on the dynasty list is stored, ask Ben for its go before the weekly pull that follows (Close Day 2027-01-01); its body took in the two findings of PR #1064's review. #790: once that run has applied a dynasty decision, #1040 is live, and Ben is asked for #790 again.
   - **#1065,** Ben's batch of page updates: when his list stands there, sort it by the table in its body and set its turn beside #999 and #964. The preview is live and dff-app-manager has asked Ben for his list.
   a. **#1006:** Ben's login step and first count are in his queue. On his counts: post them on #1006, give the team ids with him, then the store step waits for 4i.
   b. **#1004** (medium, after #963) has no go: ask once #963 is near. **#592** (low) needs a go only if it has not started by 2027-01-18.
   c. The next text PR, once #394's PR 2 is in: ADR-0008's line on the Chain `future_picks`, and ADR-0009 line 43, which names a skill that is gone (PR #1051 issuecomment-8121437329); `docs/DATA-USE.md:78` (ADP has left the published files, #1044); the two lines on `reset.md` for the role files (#884 issuecomment-8122161886); the `CLAUDE.md` sentence of #868 issuecomment-8120667792; from PR #1062, ADR-0008's line 160 (the shrink flag holds two tables now) and a line on the Chain `rollover_label`. New: ADR-0015, decision 3's 26 hours (two starts are up to 27 hours apart, plus the lateness; #93 too) and its new note (winter values, no zone for 8:00 AM) (PR #1067 issuecomment-8124511542); ADR-0024's hold, but for gsis ids (#558 issuecomment-8124511536), and the two rules on a traded player's keep.
2. **The app lane's order:** #868's PR 2 (PR #1068), then #999's PR 1; dff-app-manager moves both cards itself (#868 issuecomment-8122847753). Then #999's PR 2. #964 goes before #999 as soon as it can start. The drawing is Ben's private canvas "GM Desk overview page mock-up".
3. **The bodies that would mislead a builder:** three are left, #869, #907 and #665, after #868's PR 2 (#918 issuecomment-8122091730). None is dispatched before its rewrite.
4. **The planner's own work, in order:**
   a. **#663 and #664 are split,** each in a database half (`lane:etl`) and a page half (#1024, #1025; `lane:app`), all medium (#663 issuecomment-8098447924, #664 issuecomment-8098611223). All four are held for one go of Ben's, asked once the etl lane's work for 2027-03-01 is on `main`; the planner's ADR-0026 amendment comes with it and names `shared.team_access_facts()` (the text is in #664's body).
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #523 near its turn (its dated half is #1055), and #473 briefs 11 to 13 after brief 7's rows exist (#677 is held for a second league).
   c. **#473:** brief 4 is two PRs now, 4a and 4b (its issuecomment-8097786273), with Ben's go (issuecomment-8097917533). 4a is merged (`de64674`); its first Daily Run is 2026-12-27. On 4b's figures: whether the bar tightens goes to Ben (issuecomment-7243906914), and a solo-tackle map line may come to the planner. 4b is ticket #1056 now. Then #522 (its team bar is Ben's question, on the shadow's counts), then #523 (its row of `04e` is Ben's question). #1055, the crosswalk, waits for neither: on `main` by 2027-06-01, no go yet.
   d. **#116** needs its briefs and a place in the order; its question for Ben (the `ACTIVE` check) is asked once #522 is on `main`. #93 is held until February.
   e. **The shared standard** is in force (tools `docs/work-standard.md`, tools #487). Kinds, milestones and labels are done, and the board is checked (2026-12-27: no drift but #988, which waits for a run). Ready is this planner's column; the next to look at is #558 (brief 3), then #868's followers as the page PRs merge. No `held` comes off a ticket that waits for another one or for its turn on a file until the dispatch rules read those. Claims: an assignee is always a person; sessions assign nobody.
   f. **#429, the first hand load,** goes through #1006, on Ben's PC. Two fresh downloads of 2026-12-26 are in Ben's folder; three team names need his team id. #551's switch stands on the load. F4 of #879 (should a load survive a held Chain) goes to Ben with the decision of i.
   g. **#633** closes once dff-docs-manager has its `GOAL-RUN.md` lines in (the text: #633 issuecomment-8098202454). #895 waits for PR #865, which changes `CLAUDE.md` too. The trim of "Lanes" that makes the room is proposed (#633 issuecomment-8123239582) and rides in the same PR.
   h. **#551:** brief 2 is PR #1070, open, with the manager. Briefs 3, 4 and 7 keep their go and their turn; the rest is in 1.
   i. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918). Tools #366 is closed, so the board no longer waits. Ben uses By Milestone and the Milestones page. Left to settle by button: is that, with the age line of #981 in the weekly digest, enough, or does he want a page?
   l. **The source checks:** #454 is closed; its C1 is in #463, one run over five sites (its body; no go; after #491; built by 2027-04-15, Ben's run in May 2027).
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Three lanes, no fallback (Ben, 2026-12-26).  The order and its reasons: #884 issuecomment-8046088876, with the additions of issuecomment-8070080540, issuecomment-8092449588 and issuecomment-8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #551 brief 2 (PR #1070, goes back for two small changes); #1060 (PR #1067, for Ben's word once today's run has started); #559 PR 2 (PR #1062, goes back for F11); #1040 (merged; its first Daily Run is to be read); #394 (PR 1 is merged and its first run is right; PR 2 below); #953 (the rows are deleted; closes with the next data PR); #1006 (merged, `6c6a7dc`; open until Ben's first count); #962 (PR #1016 is merged, `ab1cc4f`; open until the first Daily Run after it publishes the choices); #988 (merged; open until a daily run publishes `nflverse`) | #558 brief 3; #954 after #953 | The two turns are ruled in #884 issuecomment-8120512475. On `run_pipeline.py`, one at a time: #559 PR 2 (at work), #558 brief 5, #394 PR 2 (daily, go given), #551 briefs 3 to 5 (7 in any free migration turn; go given at its turn: also after #559; its issuecomment-8097036284), #683 with #978 and #1041 (low, NFL data on a day when Fantrax fails), #719 with #720 (Ben's go), #981 (go given), then #996 (what PR #993 leaves in the runner; no go yet; the six advisories of PR #993 ride there). #980 (go given; PR #1043 has merged, so beside #558 brief 5). #963 (go given; after #559 and #558 brief 4). #484, with #997 riding (low). #1045 (medium, no go; before #484 when both are free: #884 issuecomment-8123246224). #790 (no go). #391 after that chain, then #392, #393 (above) and #906 (held until #392). #1056, brief 4b of #473 (medium, go given; after 4a's first Daily Run, #962, #559 PR 2 and #980; by 2027-02-15), then #522, then #523. #1055 (medium, no go; by 2027-06-01). #93 (February). #553 (go given 2026-12-26; after #559; before 2027-03-01), #1004 (after #963; no go). #393, then #566 (both by 2027-06-01; no go). #1038 (held for the vote), #1039 (held for a takeover), #1040 (at work). #663, then #664 (after the work for 2027-03-01; no go yet). #592 (low, no go needed to 2027-01-18; after #962's first publish, #559 PR 2, #553 and #980, never beside #1056; before 2027-03-01). #965 (once #964 is live). #403 (July). Held: #111 (after #523), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473 brief 7). No order yet: #116, #407, #430, #491, then #463, #475, #476, #676 |
| app | #868's PR 2 (PR #1068) | #964 (go given; after #559 PR 2; live by 2027-02-15). #999 (2; go given; PR 1 after PR #1068, gives way to #964). #1065 (medium, go given; after #1059, Ben's list and the open page PRs). #966 (after #965). #1024 (after #663), then #1025 (after #664), then #665. #548 (a record; closes once #962 does; the live save is #1030, held). #1057 (Ben's and a commissioner's test of the review page: in his queue). #869 (the folder move, after March 1). #398 (after the talk #407). #875 (held until February; its list holds the first looks in Discord). #477 (held) |
| docs | nothing (pre-flight reads: #884 issuecomment-8124118994) | #895 after PR #865; #1053, the five journey pages (go given), after #868 | #864 (Ben takes it up). #673 (4j). #746. #976 (4g). Standing: #237, #564, #884, #918 |

Parked: 10 tickets, `held` since 2026-12-26, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket. The maps #69, #151 and #162 are closed on Ben's word.

### Waiting

**On Ben, in the queue,** two open entries of this planner, each with `Session: 37d7868a-ec09-45f1-b73d-57de58165d8c`: "Settle one real row on the new review page, with one commissioner" (#1057; its Note is answered, issuecomment-8123109163), "Give the PC its database login back, then run the first count of the monthly load" (#1006). Two answered ones, on #1060 and #559, still stand there.

**On Ben, by hand:** what the commissioners still set for the bylaws: the number of teams that makes a Dispersal Draft go ahead, the date of cut day, the days of the auction, and whether Fantrax takes a salary under $2M (#864 issuecomment-8100020661); the league notice about the bot's downtime; PR #865 to SpunkyLlama (4j); the store's team-name list, before the shadow load (#429 issuecomment-8046100429).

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
| The next sweep | The times in the table of checks (#884 issuecomment-8045324747). |
| After each weekly DraftSharks pull, first for the Close Day 2027-01-01, until #1045 is merged | Every player matched by hand still has rows in the new snapshot (the check in #1045's body). |
| May 2027 | Ben's season run over the five sites (#463); then the re-cite ticket, then #464. |
| Two weeks after #1060's merge | The start times of the daily run, in the table's form. |
| January 2027, after the regular season | Does DraftSharks still serve the rest-of-season and redraft boards? If one is gone: #413 issuecomment-8004970911. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| By 2027-01-31 | #558 brief 5 is on `main`: Fantrax can renew the league on any day in February. |
| 2027-02-01 | Ask Ben for the vote's result: is a Dispersal Draft held in May (#1038), or does a new owner take the team over (#1039)? |
| By 2027-06-01 | #393 and #566 are on `main`: the Rookie Draft starts in June. |
| 2027-02-01 | Will #964, the page's locked decisions and next season, be live by 2027-02-15? If not, the question of a file for the 2027 rollover goes back to Ben. |
| February 2027 | #875, the bot's host, by button; #93's dead-man's switch. |
| 2027-01-20, 2027-01-31 | Is #962, then #559, on `main`? The page waits for both. |
| 2027-02-15 | Has one load gone through by #1006's command? The rollover needs one on or after 2027-03-01. |
| Before 2027-03-01 | #558, #963 and #553 are live (#968 is done). From that day a rollover needs the hand load (#557 issuecomment-7997688675). |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). When it closes: the ticket for the third season on Contracts and the overview (its last comment). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | #749. The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| Before any baseball build | The #678 grill. |
| With Ben, no date | The #407 grill (point-in-time injury); #864 (bylaws and money). |

### Decided since the last merged state PR

- The grill of #561: ten answers (its issuecomment-8099360282); it is closed, #393 and #566 are rewritten, #1038 and #1039 are new.
- #999: activity and pieces count the roster's season only, and carry the date of the ledger (its issuecomment-8120591613).
- 2026-12-27, Ben: go for #999, both PRs, the trade tool's profile with it (its issuecomment-8120730645).
- 2026-12-27, Ben: a pick of a year with no price costs what the same round costs in the last priced year (#1050 issuecomment-8121255827).
- 2026-12-27, Ben: a commissioner may veto a trade as an exception, on judgement; bylaws 6.3 and 6.4 stay (#1042 issuecomment-8121274675, issuecomment-8121280512; #864 issuecomment-8121275136).
- 2026-12-27, Ben: journey pages for built pages only, five (#1053).
- #93 is cut to the dead-man's switch, low and held; `--reclose` is #116's (#918 issuecomment-8121797619).
- 2026-12-27, Ben: a local preview of GM Desk, then his updates in one batch (#1059 issuecomment-8122802485); the batch is #1065.
- #559's rule: the ledger at the deadline tells `no_choice` apart and a keep of another team is checked by hand (PR #1062 issuecomment-8123456665).
- 2026-12-27, Ben: two start times for the daily run (#1060 issuecomment-8124155343); a keep goes with a traded player (#559 issuecomment-8124155741); inferred moves are never purged by age, and an unexplained one stays, marked, until the score (#551 issuecomment-8124156137).
- 2026-12-27, dff-planner: a relabelled copy follows the record (PR #1062 issuecomment-8124511523); an inferred move across March 1 is unsettled (PR #1070 issuecomment-8124511508); a Gate that fails during a season hold is part of the hold, and `02j` takes its season from the date (#558 issuecomment-8124511536).

## Reference

**Maps.** #70 in-season flows: #93 and #116 are open. #375 ETL flow and domains: the live working map. #557 rollover 2027: #553, #558 to #560, #566, #1004, #1038, #1039.  #680 baseball's first pages: backlog. Closed: #66, #69 (#111 stands alone), #71, #151, #162.

**Milestones** (what each covers and when it is done stand in its description). 4 The data refreshes itself and says when it is wrong, 5 Upkeep, 6 One list of steps, named by domain, 7 Owners and the commissioner act in GM Desk, 8 An owner sees team, contracts and cap in one place, 9 Season 2027-28 opens right (due 2027-03-01), 10 Three leagues, one sign-in, 11 Every source may be used, and is checked, 12 Our own projections beat a simple guess, 13 Off the Fantrax pages. Each open ticket has exactly one, set at filing with tier and lane.

**Labels.** `tier:low`, `tier:medium`, `tier:high`, `tier:none`; `lane:etl`, `lane:app`, `lane:docs` (`lane:general` and `backlog` were deleted 2026-12-26); `held`, `human-led` (was `owner-led`), `waits:planner`, `wayfinder:*` (the kind, on every ticket but a standing record). No `tier:haiku` label exists.

**Standing facts.**

- The Tools planner plans the owner-queue mod (tools #137 issuecomment-7132677793).
- Reddit is human-only (#452). The other sources: `docs/DATA-USE.md`, `docs/SOURCES.md`.
- **A hold says what breaks without it** (Ben, 2026-12-24; #633 issuecomment-8046350916). A date or a "waits for" with no named harm is not written.
- Advisory detail goes on no public ticket, state file or commit message while the advisory is a draft; the public record is a pointer.
- A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`, then the one-line `.pth` file of the root `preferences-detail.md`, or `check-sources` fails too.
- A merged branch behind its PR's head goes by `closeout.py`; a typed delete is refused until tools #215. The git guard reads a command's text, so a push goes in a call of its own that does not hold the word main, and a search for text that looks like a git command goes through the search tool.
- A body file for GitHub is LF. A command written for Ben is run against the real files first.
- The run tests of `scripts/run_pipeline.py` need a git repository with a commit: the gsis put-back reads git's `HEAD`.
- 2027-28 starts on 2027-03-01.

**The start line** stands in the role file.
