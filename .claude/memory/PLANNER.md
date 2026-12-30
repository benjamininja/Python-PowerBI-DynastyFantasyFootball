# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-30, 14:46Z (read comments from 14:37Z on), session b52fcfc3-747f-413b-b3da-2fd4cb7d06e5, in the app's chat `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`, at the size alarm: the read of #963 behind its brief took most of it, so such a read goes to a subagent. **Prepared:** Ben types the clear and the start line. No planner clears itself until the Tools planner ends the pause (tools #619 issuecomment-8223059492). Not compacted. State branch: `state/dff-planner` (worktree state-planner; GitHub deletes the branch when its PR merges: push it again). Last state PR: #1084, merged 2026-12-27; the next one is due at a check-in. Current block: 112 lines, about 17207 bytes.

### Next (in order)

00. **First: the resets.** dff-etl-manager was reset at 14:40Z, on its own ask; docs and app were at work and not due. The app manager's Saved still says "prepared" from 14:12Z, before its reset at 14:14Z. Then `waits:planner`: nothing carried it at 14:34Z.
000. **The overview for Ben comes first** (the new start line, on `main` with PR #1170, asks for it): what waits on him, each manager's work by milestone, the open plans.
0. **2026-12-30, the day is running**. `main` is at `7a276df`.
   - **The portal of the three leagues answers 404** since today, and the partner's repository `hod-decision-engine` is not visible (#1154 issuecomment-8220758754). Ben asks the partner. dff-app-manager looks again on 2026-12-31 (#1154). Still gone then: ask Ben again, and look at PR #865's list (#673 issuecomment-8220824174) and #1147's open question.
   - **etl:** the Daily Run of 2026-12-30 had not run at 14:35Z. It is the first with the new database password: a refused login means a new entry for Ben (#1006 issuecomment-8221286054). After it: #1125, #522's counts, and the pick owners of #394; then #1135. In flight: PR #1171 (#1045), ruled A on F1 and answered by its builder (PR #1171 issuecomment-8224291563); PR #1175 (#1174), read, no plan breach, then Ben's merge word; PR #1177 (#551 brief 3), in review, then Ben's merge word.
   - **app:** #1107 PR 2 is being built. **#1164** waits for a heavy place; its dispatch needs no word.
   - **#1108** waits for #1107 and **#1139** (low, brief in its body; read again when #1107 is closed). Its own brief comes then (packet: issuecomment-8187032655), then his go.
   - **#1147** (medium, etl) is cut in two PRs, in its body: the record, then the use. PR 1 comes after #1109; its brief 1 and Ben's go when #1109 starts. Its date can move (#884 issuecomment-8222836133).
1. **This planner, first:**
   - **#1176** (medium, app; where the commissioners see which contracts Fantrax still has wrong after March 1): **Ben chose the Contracts page** (issuecomment-8224324240; the body is corrected). Next is its brief, then his go; after #1107; live by 2027-02-28.
   - **#1004** (medium, etl; after #963, the same file): the open point has a likely answer (issuecomment-8224220811). Write its brief, then ask Ben's go.
   - **#1106** (medium, etl; a decision that the run refuses says so on the review page): no go. **Its brief is next here once PR #1171 is merged**, with the point its body leaves open; then Ben's go; by 2027-05-01.
   - **#1006, the hand load by button:** once PR #1175 is on `main`, a short entry for Ben's queue: download the two files, drag them in, start `count-hand-load`; nothing else goes into that repository. The Fantrax page is `transactions/history`, views `CLAIM_DROP` and `TRADE`; where its download button stands is on no ticket: ask Ben. The first upload makes the repository's branch. It takes the two points of issuecomment-8222551341. After the first count: give the team ids with him. The first store waits for 4i.
   - **A date that holds work** is a question of its own to Ben, with what it protects, what waits, what happens if it is lifted, and who set it (tools #642). The table of dates: #884 issuecomment-8222836133.
   - **The trim of the state files** (#884 issuecomment-8224186530): each manager does it at its next save. dff-app-manager posts its left-over how-to notes there; name their place.
   - **#484 with #997** (low) goes after #1045, and needs no turn on `scripts/run_pipeline.py` any more (#484 issuecomment-8223121037); #1109 takes its one comment there.
   - **#864, the bylaws:** the draft (issuecomment-8126832893) holds every answer of Ben's (issuecomment-8164305769). Left: the theme (14, the commissioners pick), Fantrax's price for 2027-28 (the champion's prize is $510 at a fee of $125), the hours of the night clock, part C. **#1113** waits for the other commissioner's answers, which Ben asks for (his queue): put them in its table.
   - **The calendar.** #1111 (database, medium, etl) has its brief and **Ben's go** (issuecomment-8165348121); its turn is after #1147 PR 1; planned for 2027-04-01, and it can move by some weeks. #1112 (page and form, medium, app; after #1111 and #1108) has no brief and no go.
   - **#1166** (medium, etl; the last owner steps that need the database password get a button): Ben's go is given, no date, before #906.
   - **#953:** Ben's two starts are in his queue. dff-etl-manager reads the published table after them; #954 waits for the result, and takes two texts of PR #1168 (its issuecomment-8223494633).
   - **#790:** no run has applied a dynasty decision yet. Once one does, Ben is asked for it again.
   - **#1173** (low, etl; in an early renewal the scored history follows the date): after #1125 closes, then to Ready; on `main` by 2027-01-31.
   - **#1109** (low) takes its leftovers. **#1115** (medium; where a bought Reinvestment Tier is recorded: settled, in its body) has no brief and no go; after #1111.
   - **Next text change of `mouserat_trade-bud/CLAUDE.md`:** its rule on roles names the pages and their scripts, not `desk.css` (PR #1170's review, F1).
2. **The app lane's order:** #1107 PR 2 (in work) with #1164 beside it, PR 3, #1139, #1108, #1176, #1112. #1176 has a date and may go before #1139.
3. **#1072** (the hand load settles inferred moves, at the switch) is held for the score of #551; its brief is written when the hold ends.
4. **The planner's own work, in order:**
   - **Two marks from the weekly sweep of 2026-12-30:** the closed #988 still carries `held`: take it off. #237 has no kind label, which is right for a standing record (tools `docs/work-standard.md`): nothing to do.
   a. **#663 with its page half #1024** (medium; #663 issuecomment-8098447924) is held for one go of Ben's, asked once the etl lane's work for 2027-03-01 is on `main`. **#664 with #1025, the live view as another owner, is in the backlog** (Ben, 2026-12-30): the research #1169 comes first, held until an owner's problem needs it or #1024 is on `main`. Then ask Ben too whether #665 goes without the view.
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #523 near its turn (its dated half is #1055), and #473 briefs 11 to 13 after brief 7's rows exist (#677 is held for a second league).
   c. **#473:** #1125 puts 01h and 02i into the Daily Run, which fills them. Of brief 10 the steps of 7 and 9 are left. Then #522 (item 0; its counts go to Ben with the two questions in its body), then #523 (its row of `04e` is Ben's question). #1055, the crosswalk, waits for neither: on `main` by 2027-06-01, no go yet.
   d. **#116** needs its briefs and a place in the order. Its question for Ben (the `ACTIVE` check: drop it, or check the points of #522) is asked with #522's first counts. #93 is held until February.
   e. **The shared standard** is in force (tools `docs/work-standard.md`, tools #487). Ready is this planner's column. No `held` comes off a ticket that waits for another one or for its turn on a file until the dispatch rules read those.
   f. **#429, the first hand load,** goes through #1006's button. Three team names need Ben's team id. #551's switch stands on the load. F4 of #879 (should a load survive a held Chain) goes to Ben with the decision of i.
   g. **#1133** (the sign-in lines of the rule text) waits for #996.
   h. **The builders' settings file** gains three read-only Microsoft Learn tools (Ben's yes: #564 issuecomment-8188329561). Ben writes the file: put the exact text in his queue with the next change it needs, or before the first brief that asks for `/microsoft-docs`.
   i. **After the first store:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673; it takes `main` in first, for the root `CLAUDE.md`): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918). Ben uses By Milestone and the Milestones page. Once he has seen #981's age line in a digest: is that enough, or a page?
   l. **The source checks:** #463, one run over five sites (its body; no go; after #491; built by 2027-04-15, Ben's run in May 2027).
   m. **#551:** brief 4 (lines: issuecomment-8124975929) is read again after brief 3's merge and one saved day, with a filtered read of the captures; briefs 4 and 5 have their go.
   n. **The end of a lane** (#884 issuecomment-8185980538): who takes its open items. The text is proposed there, for the next change of "Lanes" in `GOAL-RUN.md`.
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day (#564 issuecomment-7239843007): the Tools planner says on #564 whether a fix is left; only then ask Ben for the day. A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Three lanes, no fallback (Ben, 2026-12-26). The order: #884 issuecomment-8046088876, 8070080540, 8092449588 and 8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #551 brief 3 (PR #1177); #1045 (PR #1171); #1174 (PR #1175); #522 and #1125 (merged; each open until a Daily Run has shown its result); #394 (merged; open until a Daily Run has published the pick owners); #558 brief 5 (merged); #1079 (open for the next Close Day's draft years); #1060 (open for the start times, from 2027-01-10); #953 (Ben's two starts); #1006 (the first count) | #963 (free to dispatch); #1135 (low) after #1125's proof, by 2027-02-15 | #1173 (low) after #1125; #954 after #953. On `run_pipeline.py`, one at a time (#551 issuecomment-8222898464; #884 issuecomment-8120512475): #551 brief 3, #1109 (low), #1147 PR 1 (medium, no go), #1111 (medium, go given), #1041 (low) with #1130 (low), #719 with #720 (Ben's go), #981 (go given; issuecomment-8124820177), then #996 (no go yet; the six advisories of PR #993 ride there). #1128 (low; by 2027-03-01). #484, with #997 riding (low; after #1045). #1106 (medium, no go; after #1045). #1004 (after #963; no go). #1115 (medium, no go; after #1111; by 2027-06-01). #790 (no go). #391 after that chain, then #392, #393 and #906 (held until #392). #523, after #522 (by 2027-02-15). #1055 (medium, no go; by 2027-06-01). #393, then #566 (both by 2027-06-01; no go). #1166 (go given; before #906). #93 (February). #1038 (held for the vote), #1039 (held for a takeover), #663 (after the work for 2027-03-01; no go yet). #403 (July). Held: #664 (#1169), #1072 (the score of #551), #1075 (the grill of #560), #111 (after #523), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473 brief 7). No order yet: #116, #407, #430, #491, then #463, #475, #476, #676 |
| app | #1107 PR 2 (being built) | #1164 (medium, waits for a heavy place) | #1107 PR 3, #1139 (low), #1108, #1176 (medium, no go), #1112. #1024 (after #663 and #1107), then #665. #869 (held until 2027-03-01, no go). #398 (after the talk #407). #875 (held until February; its list holds the first looks in Discord). #1025 (held, #1169), #1169 (backlog research), #477 (held) |
| docs | none | none | #1163 (held; after 2027-03-01). #1133 (after #996). #864 (above). #1113 (the other commissioner). #673 (4j). #746. #1131 (parked). Standing: #237, #564, #884, #918 |

### Waiting

**On Ben, in the queue,** `Session: b52fcfc3-747f-413b-b3da-2fd4cb7d06e5`. No decision. Actions: "Ask the other commissioner which values were meant: five places where the bylaws and Fantrax differ" (#1113); "Take the three removed sources out of the published rookie rankings: two starts in one sitting" (#953; after a Daily Run with a green mark).

**On Ben, by hand:** for the bylaws: the theme, the hours of the night clock, and whether Fantrax takes a salary under $2M (#864 issuecomment-8100020661); the league notice about the bot's downtime; PR #865 to SpunkyLlama (4j), after his answer on the missing page.

**On others.** SpunkyLlama: what became of `hod-decision-engine` (Ben asks him); does Fantrax keep the team ids at a renewal (issue 5 there; dff-docs-manager looks for the reply, for #1147); PR #865 (4j). The Tools planner: item 5, and Ben's global rules file, which still says to compact at a seam.

### Peers

Send to the `local_...` id; a clear keeps it.

- dff-docs-manager (docs, and the shared jobs; until 2026-12-26 dff-builder-manager): local_fd87506e-7690-4e1f-ae83-0d6c84f5b025.
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0.
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc.
- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03.
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4.
- tools-docs-manager: local_44738773-607b-4ac2-8ec2-96d91af60650.
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a.
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a.

### Reads and checks due

| When | What |
|---|---|
| The next sweep | The times in the table of checks (#884 issuecomment-8045324747). |
| After each weekly DraftSharks pull, first for the Close Day 2027-01-01, until #1045 is merged | Every player matched by hand still has rows in the new snapshot (the check in #1045's body). |
| May 2027 | Ben's season run over the five sites (#463); then the re-cite ticket, then #464. |
| January 2027, after the regular season | Does DraftSharks still serve the rest-of-season and redraft boards? If one is gone: #413 issuecomment-8004970911. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| By 2027-01-31 | #558 brief 5 is on `main`: Fantrax can renew the league from February. |
| 2027-01-08 | A queue entry with the text that offers the league the Dispersal Draft; the last day to join is 2027-02-28 (#864 issuecomment-8163295786). |
| 2027-03-01 | Ask Ben for the result: is a Dispersal Draft held in May (#1038, two months of work), or does a new owner take the team over (#1039)? |
| By 2027-06-01 | #393 and #566 are on `main`: the Rookie Draft starts in June. |
| 2027-02-01 | #1080: no import in Fantrax. Ask Ben once how the about 1,100 contract changes of March are made by hand, with that day's count (its issuecomment-8127192875). |
| Fantrax's renewal, February 2027 | Compare the 28 team ids with those of 2026-27 (#1147). |
| February 2027 | #875, the bot's host, by button; #93's dead-man's switch. |
| 2027-02-15 | Has one load gone through by #1006's button? The rollover needs one on or after 2027-03-01. |
| Before 2027-03-01 | #558, #963 and #1128 are live. From that day a rollover needs the hand load (#557 issuecomment-7997688675). |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). When it closes: the ticket for the third season on Contracts and the overview, and #1075 (its last two comments). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | #749. The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| Before any baseball build | The #678 grill. |
| With Ben, no date | The #407 grill (point-in-time injury); #864 (bylaws and money). |

### Decided since the last merged state PR

- 2026-12-30, Ben: the contracts that Fantrax still has wrong after March 1 show on the Contracts page, for every signed-in owner (#1176 issuecomment-8224324240).
- 2026-12-30, dff-planner: F1 of PR #1171 is ruled A (PR #1171 issuecomment-8224139886); #963 reads the current roster, not the Roster State (its issuecomment-8224170164); the state files are trimmed (#884 issuecomment-8224186530).
- 2026-12-30, Ben: the private repository's name may stand in the code (#1006 issuecomment-8223910678); the role switch in the preview, and the live view to the backlog (#1164 issuecomment-8223459862).
- 2026-12-30, Ben: the roster capture goes right after PR #1100, and a date that holds work is asked as a question of its own (#551 issuecomment-8222898464, tools #642).
- 2026-12-30, Ben: the player table of the team page (#1107 issuecomment-8222733994); a button for each rare owner step (#1166 issuecomment-8222733996); the monthly hand load is a button (#1006 issuecomment-8221562333); five ADRs are rewritten after 2027-03-01 (#1163).
- 2026-12-29, Ben: #1107's answers and go (its issuecomment-8186612536, issuecomment-8186806740); #522's go (its issuecomment-8187837390); a team's key (#1147 issuecomment-8189596323); saves at evening and after a compact (tools #427, #628).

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
- 2027-28 starts on 2027-03-01.

**The start line** stands in the role file.
