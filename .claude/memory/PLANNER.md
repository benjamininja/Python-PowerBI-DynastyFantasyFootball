# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-30, 18:20Z, session 2eb28b5e-12a7-402f-9ecf-938144667cc2, in the app's chat `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`. **Prepared for the night: a relaxed end of the day since 18:05Z, on Ben's word.** Not compacted since the clear of 17:52Z. No background run or subagent is at work, and no question is open. The accuracy pass was made at 18:15Z with `state_refs.py`; not checked: the tools tickets beyond #658 and #659. No planner clears itself while tools #619 has the pause. State branch: `state/dff-planner` (worktree state-planner; GitHub deletes the branch when its PR merges: push it again). Last state PR: #1084, merged 2026-12-27; the next one is due at a check-in.

### Next (in order)

**The morning first:**

- **dff-etl-manager** is prepared (`a167f5a`) and has work: reset it (the app refuses while its chat is open on Ben's screen). First PR #1203 (#1106): the review, then Ben's merge word; dff-planner's read is on the PR, no breach. Then #1204.
- **dff-app-manager** is prepared (`adbcb0f`) and has work: reset it. First a fresh builder for #1107 PR 3, on the same branch; the second one saved at 300K with no PR (#1107 issuecomment-8228500543).
- **dff-docs-manager** is prepared (`a979869`) and has no work before PR #1203 is merged: then the pull. It stays closed until then.

Between two items: `waits:planner`, issues and PRs.

1. **The next batch of goes, on Ben's wish of 2026-12-30 to approve in batches.** Four, in one pop-up. Three are written, and their commands went through `settings_lint.py`:
   - **#1205, the pick prices** (medium). Ben would see: the prices of future picks on Trade-Bud move once, by what the market moved since July, then follow it weekly.
   - **#996** (medium). Ben would see: the refresh page loses five stopped rows and the Login column.
   - **#1055** (medium). Ben would see: a rookie or a pickup has his value and link the day after he is rostered.
   - **#391: still to write.** The table of flows from issuecomment-8229117931, `04d` out of it (#1205), and the steps new since 2026-12-27; it then changes no data.
   After a go: the ticket's line "No go yet", its place on #884 (issuecomment-8229935036) and Ready. #981's table still says that `dim_pick_value_curve` waits for #391: it is #1205 now.
2. **#1204, both trade lists by the icon** (low, Ben's go: #1006 issuecomment-8229923581). **Move its card to Ready before the reset of dff-etl-manager.** Ben has saved all three files into `upload` already (completed trades 196 rows, all trades 316, claims and drops 468; every completed row is in the list of all trades): they are right and stay, and he is asked for no file again. Once #1204 is on `main`: one queue entry, double-click, read, `y`, then `count-hand-load`; not `store-hand-load`. The icon is made. **Ben never approved "completed trades only": no text says so again.**
3. **The merge word in advance is live** (tools #659, tools PR #658, `d84bc29`; the Tools planner's line: #884 issuecomment-8229899272). At the reset of dff-etl-manager: tell it that Ben's word for #981, #719 with #720 and #1041 (#884 issuecomment-8228570364) counts now, by the rule's conditions. **Tools PR #662:** the Tools planner asks for one line there on `.github/workflows/vendor-check.yml`, echo lines only: "no objection", or what is wrong. No hurry.
4. **#522, after the first Daily Run with brief 2** (PR #1202 is merged): its counts go to Ben with the two questions in the body, and #116's question with them. Fewer than 14 of 28 teams within 0.01 in period 11 or 12 comes here first. Then read #523 again.
5. **#1147, the team names:** Ben's go for both PRs is given (issuecomment-8227578716). To Ready once #1106 is merged; brief 2 once PR 1 is.
6. **When #1106 is closed:** #1193 to Ready (low, lane app; Ben's go: issuecomment-8227223166), and #551 brief 4 may start (issuecomment-8228548282).
7. **#1188** (medium, lane app, Ben's go: issuecomment-8226016411): once PR 3 of #1107 is merged, read it against `main` and move it to Ready. #1139 follows and is read again then.
8. **#1173** (low) is complete, and #522 brief 2 is merged: to Ready.
9. **#1180, the offers:** four points are open for the next talk (issuecomment-8225993697), once #1188 is live and one load has gone through. The rule at the head of its body gets Ben's answer of #1006 then.
10. **#1176** has Ben's go: read again, and to Ready once #1107 is closed.
11. **#551:** a pool status other than `T` and `FA` comes here; the switch to the ledger waits until a live reply has shown a dropped player.
12. **#953:** after Ben's two starts `fact_rookie_rankings` has 423 rows.
13. **#1178** (issuecomment-8224494795): read again once the script of tools #648 is live.
14. **The partner's side:** #1147's open question and PR #865's list (#673 issuecomment-8220824174).
15. **When #1107 closes:** #1108's brief (packet: issuecomment-8187032655), then #1112's.
16. **After the first store of a hand load:** the leave-shadow decision for Ben (#770 issuecomment-7243792330; F4 of PR #928; F4 of #879), then #1072's brief. With the first count: the team ids of three names with Ben.
17. **Bylaws, #864:** what is left stands in the draft (issuecomment-8126832893).
18. **After #996 is merged:** the line of `.claude/agents/fantrax-payload-analyst.md` for #1133's PR (#1133 issuecomment-8229069511).
19. **Later, for Ben:** three read-only tools for the builders' settings (#564 issuecomment-8188329561); the goes of #663 with #1024, once the etl work for 2027-03-01 is on `main`; briefs for #1115, #116 and #473's 11 to 13; the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's day (#564 issuecomment-7239843007).

### Lane board

The order of all work: #884 issuecomment-8046088876, 8070080540, 8092449588, 8093189240, 8120512475, 8190439731, 8225327100, 8226020754, 8227376701, 8228570364, 8229935036 (the newest). A date that holds work: issuecomment-8222836133.

| Lane | In flight | Next, in order | Waits |
|---|---|---|---|
| etl | #1106 (PR #1203: the review, then Ben's word). Open until a run or a step of Ben's shows the result: #522, #953, #1006, #1060, #1079, #1182 | Two side by side: #551 brief 4, #1147, #1111; and #1204, #1195, #1128, #1173, #1135. On `run_pipeline.py`: #1147 PR 1, #1205, #1111, #1041 with #1130, #719 with #720, #981, #996, #1055, then #391, #392, #393, #566. Beside it: #1166, #523, #954 | #93, #111, #403, #462, #464, #475, #476, #478, #663, #664, #676, #1038, #1039, #1072, #1075, #1115, #1180. No order yet: #116, #407, #430, #491 then #463, #790 |
| app | #1107 PR 3 (`a1107-team-page`, saved, no PR yet), #1164 (open until Ben has used the role switch once) | #1188, #1139, #1108, #1176, #1112; #1193 after #1106 | #398, #477, #665, #869, #875, #907, #1024, #1025, #1169, #1178 |
| docs | #1200 (open until the first new builder has the new form) | none | #673, #864, #1113, #1131, #1133, #1163. Standing: #237, #564, #746, #884, #918 |

Held, a map or a list, with nothing to do now: #70, #375, #452, #624, #677, #679, #680, #681, #877, #906, #1030.

### Waiting

**On Ben, in the queue,** `Session: 2eb28b5e-12a7-402f-9ecf-938144667cc2`, two Actions: "Ask the other commissioner which values were meant: five places where the bylaws and Fantrax differ" (#1113); "Take the three removed sources out of the published rookie rankings: two starts in one sitting" (#953).

**On Ben, by hand:** the partner's line for PR #865, then its merge word; the open points of the bylaws; the league notice about the bot's downtime.

**On others:** the Tools planner: tools #648 (#1178), the shared how-to notes (#884 issuecomment-8225275900), #564's advisory. The partner: does Fantrax keep team ids at a renewal (#1147).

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
| Before 2027-03-01 | #1128 and #1176 are live (#557 issuecomment-7997688675) |
| February 2027 at a renewal, and 2027-03-01 | the season hold and the first run of 2027-28 (#558 issuecomment-8228572776) |
| 2027-03-01 | Ben: is a Dispersal Draft held (#1038), or a takeover (#1039) |
| May 2027 | Ben's run over the five sites (#463, then #464) |
| By 2027-06-01 | #393, #566 and #1055 are on `main` |
| August 2027 | #941: build it or close it |
| Before the 2027 trade deadline | the grill #560, then #1075; once the date is set: #749 |
| The next sweep | the times in the table of checks (#884 issuecomment-8045324747) |
| No date, with Ben | the grills #407 and #678; #918: is #981's age line enough |

### Decided since the last merged state PR

Each decision stands on its ticket. Ben's of 2026-12-30 that a new session must know: #1006 (two trade files a month; offers never reach the ledger), #884 (four merges ahead), #1147, #1176, #1180, #1188. dff-planner's: #996, #1055 and #1205 (their briefs), PR #1203 (its read: no breach).

## Reference

**Maps.** #70 in-season flows: #93 and #116 are open. #375 ETL flow and domains: the live working map. #557 rollover 2027: #560, #566, #1038 and #1039 are open.  #680 baseball's first pages: backlog. Closed: #66, #69 (#111 stands alone), #71, #151, #162.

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
