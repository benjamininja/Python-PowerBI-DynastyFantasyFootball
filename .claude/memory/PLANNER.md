# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-30, 17:01Z, session a3828a2f-928e-4d59-8c10-0001562e8a73, in the app's chat `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`. **Prepared, at the size alarm:** Ben types the clear and the start line. Not compacted since the clear of 16:36Z. No background run or subagent is at work, and no question is open. No planner clears itself until the Tools planner ends the pause (tools #619 issuecomment-8223059492). Resets by this planner today: all three managers at about 15:43Z, dff-app-manager at 16:18Z and 16:50Z, dff-etl-manager at 16:28Z and 17:02Z. State branch: `state/dff-planner` (worktree state-planner; GitHub deletes the branch when its PR merges: push it again). Last state PR: #1084, merged 2026-12-27; the next one is due at a check-in. Current block: 85 lines, 9,496 bytes; the read list 20,198 bytes with it.

### Next (in order)

Between two items: `waits:planner`, issues and PRs. **First, on Ben's word of 17:00Z that what takes too long comes right after the clear** (answered so far on the tickets; dff-etl-manager waits for a and b):
   a. **#522, brief 2** (issuecomment-8228266824): Fantrax's `position` is the lineup slot. The three shared slots ID, RWT and SFX get their pay rule, traced to its source (#473 issuecomment-7244163995: by the measured ratios a DB or DL in a shared slot seems paid as a LB; TE is not settled), and the line of the codes stands alone (N1). Still a shadow. Then read #523 again.
   b. **#551, brief 4** (issuecomment-8228266784): it need not wait for a status code. Read it against `main` with issuecomment-8097036284, 8124511534 and 8124975929, then say on #551 that it may go, and give it its place.
   c. **#558** (issuecomment-8228266869): check the five briefs (PRs #571, #938, #1083, #899, #1100) against the body's Done when, the season-one equality check too; then close it, or ask Ben if closing a stage is his.

1. **Ben's trade file (#1006).** Unchanged at 16:39Z: the file in `upload` is still the list of all offers (316 rows, the same bytes as the kept copy). When he says it is saved, or when it changes on the PC: count its rows, counts only (issuecomment-8225045091). About 196 rows and no older trade that the log lacks: write on #1006 that it is right, and tell Ben to go on with his queue entry.
2. **#1147, the team names:** brief 1 is in the body, and Ben's go for both PRs is given (issuecomment-8227578716). To Ready once #1109 and #1106 are merged. Brief 2 once PR 1 is merged.
3. **When #1106 is closed:** #1193 to Ready (low, lane app; both have Ben's go: issuecomment-8227222109, issuecomment-8227223166). **#1182** is with its builder (PR #1196: the plain stop, ruled in its issuecomment-8227792711, then F13 and F14); after its merge, Ben's one step (the desktop icon, in the ticket's body) goes to his queue.
4. **#1188, the activity in units** (medium, lane app, Ben's go: issuecomment-8226016411): once PR 3 of #1107 is merged, read it against `main` and move it to Ready. #1139 follows it and is read again then.
5. **#1180, the offers:** Ben's rounds two and three stand in issuecomment-8225687807 and issuecomment-8225993697. Four points are open for the next talk, once #1188 is live and one monthly load has gone through; #1182 is read again then for the third file.
6. **#1176** has Ben's go: read again, and to Ready once #1107 and #1194 are closed.
7. **#551, the statuses of the roster capture:** none was seen yet (1,128 rows, all on a roster). A code other than `T` and `FA` comes here; the switch to the ledger waits until a live reply has shown a dropped player. The two texts left by the review of PR #1177 are in brief 1 of #1147.
8. **The Daily Run of 2026-12-30 is green** (16:53Z, data PR #1198 merged as `a95a2be`) and read by dff-etl-manager; #1125 and #394 are closed. The questions to Ben in the bodies of #522 and #116 wait for the run with #522's brief 2. **#953:** Ben was told that his two starts can go, and his queue entry says so; after them, `fact_rookie_rankings` has 423 rows.
9. **#1178** is answered (issuecomment-8224494795); read it again once the script of tools #648 is live.
10. **The partner's side:** #1147's open question and PR #865's list (#673 issuecomment-8220824174).
11. **When #1107 closes:** write #1108's brief (packet: issuecomment-8187032655), then #1112's.
12. **#1173** (low): read it, then to Ready; #1125 is closed.
13. **After the first store of a hand load:** the leave-shadow decision for Ben (#770 issuecomment-7243792330; F4 of PR #928; F4 of #879), then #1072's brief. With the first count: the team ids of three names with Ben.
14. **Bylaws, #864:** what is left stands in the draft (issuecomment-8126832893). **PR #865:** the partner's line, then the merge word (#673).
15. **For Ben's hand, later:** three read-only tools for the builders' settings (#564 issuecomment-8188329561).
16. **Goes to ask later:** #663 with #1024, once the etl work for 2027-03-01 is on `main`; briefs for #1115, #1055, #116, and the split of #523 and of #473's briefs 11 to 13.
17. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's day (#564 issuecomment-7239843007).

### Lane board

The order of all work: #884 issuecomment-8046088876, 8070080540, 8092449588, 8093189240, 8120512475, 8190439731, 8225327100, 8226020754, 8227376701. A date that holds work: issuecomment-8222836133.

| Lane | In flight | Next, in order | Waits |
|---|---|---|---|
| etl | #1109 (PR #1197), #1194 (PR #1199), #1182 (PR #1196). Open until a run or a step of Ben's shows the result: #522, #551, #558, #953, #1006, #1060, #1079 | In Ready: #1106, #1195, #1128, #1135. Then #1173. By turn on `run_pipeline.py`, after #1109: #1147, #1111, #1041 with #1130, #719 with #720, #981, #996, then #391, #392, #393, #566. Beside it: #1166, #1055, #523, #954 | #93, #111, #403, #462, #464, #475, #476, #478, #663, #664, #676, #1038, #1039, #1072, #1075, #1115, #1180. No order yet: #116, #407, #430, #491 then #463, #790 |
| app | #1107 PR 3 (builder `a1107-team-page`, the second one, on brief 3 with its new point 8: issuecomment-8227651854), #1164 (merged; open until Ben has used the role switch once) | #1188, #1139, #1108, #1176, #1112; #1193 after #1106 | #398, #477, #665, #869, #875, #907, #1024, #1025, #1169, #1178 |
| docs | none | none | #673, #864, #1113, #1131, #1133, #1163. Standing: #237, #564, #746, #884, #918 |

Held, a map or a list, with nothing to do now: #70, #375, #452, #624, #677, #679, #680, #681, #877, #906, #1030.

### Waiting

**On Ben, in the queue,** `Session: a3828a2f-928e-4d59-8c10-0001562e8a73`, three Actions: "Save the trade file again with completed trades only, then upload both files and start the count" (#1006); "Ask the other commissioner which values were meant: five places where the bylaws and Fantrax differ" (#1113); "Take the three removed sources out of the published rookie rankings: two starts in one sitting" (#953).

**On Ben, by hand:** the partner's line for PR #865; the open points of the bylaws; the league notice about the bot's downtime.

**On others:** the Tools planner: tools #648 (his plan, #1178), the shared how-to notes (#884 issuecomment-8225275900), #564's advisory, and Ben's global rules file, which still says to compact at a seam. The partner: does Fantrax keep team ids at a renewal (#1147).

### Peers

Send to the `local_...` id; a clear keeps it.

- dff-docs-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc
- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4
- tools-docs-manager: local_44738773-607b-4ac2-8ec2-96d91af60650
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a

### Reads and checks due

| When | What |
|---|---|
| 2027-01-08 | queue entry: the league is offered the Dispersal Draft (#864 issuecomment-8163295786) |
| By 2027-01-18 | the go-word trial's count on #746, and Ben's button |
| January 2027 | does DraftSharks still serve its boards (#413 issuecomment-8004970911) |
| 2027-02-01 | #1080, with that day's count (issuecomment-8127192875) |
| February 2027 | #875, the bot's host; #93; at Fantrax's renewal the 28 team ids (#1147) |
| 2027-02-15 | has one load gone through by #1006's button |
| Before 2027-03-01 | #558, #1128 and #1176 are live (#557 issuecomment-7997688675) |
| 2027-03-01 | Ben: is a Dispersal Draft held (#1038), or a takeover (#1039) |
| May 2027 | Ben's run over the five sites (#463, then #464) |
| By 2027-06-01 | #393, #566 and #1055 are on `main` |
| August 2027 | #941: build it or close it |
| Before the 2027 trade deadline | the grill #560, then #1075; once the date is set: #749 |
| The next sweep | the times in the table of checks (#884 issuecomment-8045324747) |
| No date, with Ben | the grills #407 and #678; #918: is #981's age line enough |

### Decided since the last merged state PR

Each decision stands on its ticket. Ben's, 2026-12-29 and 2026-12-30: #522, #551, #1006, #1106 with #1193, #1107, #1147, #1163, #1164, #1166, #1154, #1176, #1180, #1182, #1187, #1188. dff-planner's: #484, #522, #551, #884, #963, #997, #1106, #1107 (point 8 of brief 3), #1128, #1178, #1182 (the plain stop), #1193, #1194, #1195, PR #1171, PR #1177, PR #1192 (its read: no breach).

## Reference

**Maps.** #70 in-season flows: #93 and #116 are open. #375 ETL flow and domains: the live working map. #557 rollover 2027: #553, #558 to #560, #566, #1004, #1038, #1039.  #680 baseball's first pages: backlog. Closed: #66, #69 (#111 stands alone), #71, #151, #162.

**Milestones** (what each covers and when it is done stand in its description). 4 The data refreshes itself and says when it is wrong, 5 Upkeep, 6 One list of steps, named by domain, 7 Owners and the commissioner act in GM Desk, 8 An owner sees team, contracts and cap in one place, 9 Season 2027-28 opens right (due 2027-03-01), 10 Three leagues, one sign-in, 11 Every source may be used, and is checked, 12 Our own projections beat a simple guess, 13 Off the Fantrax pages. Each open ticket has exactly one, set at filing with tier and lane.

**Labels.** `tier:low`, `tier:medium`, `tier:high`, `tier:none`; `lane:etl`, `lane:app`, `lane:docs` (`lane:general` and `backlog` were deleted 2026-12-26); `held`, `human-led` (was `owner-led`), `waits:planner`, `wayfinder:*` (the kind, on every ticket but a standing record). No `tier:haiku` label exists.

**Standing facts.**

- **The board** (`tools/board.py` of the central checkout, board 2; `items --limit 1000` gives every card).
- Parked: 10 tickets, `held` since 2026-12-26, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket.
- The Tools planner plans the owner-queue mod (tools #137 issuecomment-7132677793).
- Reddit is human-only (#452). The other sources: `docs/DATA-USE.md`, `docs/SOURCES.md`.
- **A hold says what breaks without it** (Ben, 2026-12-24; #633 issuecomment-8046350916). A date or a "waits for" with no named harm is not written.
- Advisory detail goes on no public ticket, state file or commit message while the advisory is a draft; the public record is a pointer.
- A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`, then the one-line `.pth` file of the root `preferences-detail.md`, or `check-sources` fails too.
- A merged branch behind its PR's head goes by `closeout.py`; a typed delete is refused, and stays so (tools #215). The git guard reads a command's text, so a push goes in a call of its own that does not hold the word main, and a search for text that looks like a git command goes through the search tool.
- A body file for GitHub is LF. A command written for Ben is run against the real files first.
- The run tests of `scripts/run_pipeline.py` need a git repository with a commit: the gsis put-back reads git's `HEAD`.
- Ben's private repository is a clone beside this one on the PC: `upload` is his inbox, `offers` is kept off GitHub by the clone's own exclude file (#1006 issuecomment-8224962498, #1180).
- 2027-28 starts on 2027-03-01.

**The start line** stands in the role file.
