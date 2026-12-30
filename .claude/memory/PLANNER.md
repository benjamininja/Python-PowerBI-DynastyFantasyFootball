# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-30, 13:50Z, session eb0b5171-6f6d-441c-b619-380f3208e171, in the app's chat `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`. At work, **not prepared.** No planner clears itself until the Tools planner ends the pause (tools #619 issuecomment-8221629721). Not compacted. At a start: the size alarm came after about ten minutes of work, so read an ADR or a PR's diff in parts, give a long read to a subagent, and use `git grep`, `git -C` and `gh --repo`. State branch: `state/dff-planner` (worktree state-planner; GitHub deletes the branch when its PR merges: push it again).

### Next (in order)

00. **#1140's PR C is open: PR #1162** (head `a7aba58`, the six advisories of its review taken in; branch `docs/1140-last-adr-texts`, worktree `p1140-adr`). dff-docs-manager makes the re-proof at that head and asks Ben's merge word. Once it is merged, #1140 closes. The five other ADRs are #1163, held until the work for 2027-03-01 is on `main`.
0. **2026-12-30, the day is running** (first pieces per lane: #884 issuecomment-8190439731). `main` is at `7aa6a20`. All three managers are at work. **dff-app-manager is past 335K tokens and was prepared at 13:24Z;** Ben has its chat open, so the app refused the clear, and it took up #1155 on his word. Reset it once its builder is done and the chat is closed on his screen.
   - **The portal of the three leagues answers 404** since today, and the partner's repository `hod-decision-engine` is not visible (#1154 issuecomment-8220758754). Ben keeps the link and asks the partner. #1154 is open again, held for one look by dff-app-manager on 2026-12-31. Still gone then: ask Ben again, and look at PR #865's list of projects (#673 issuecomment-8220824174) and at #1147's open question.
   - **etl:** the Daily Run of 2026-12-30 had not run at 13:14Z. **It is the first with the new database password** (#1006 issuecomment-8221286054): a refused login means a new entry for Ben. After it: #1125, #522's counts, #965, #592, and the pick owners of #394 (PR #1159 is merged, `71626f5`); then #1135.
   - **app:** #1107's PR 1 is merged (PR #1160, `3cc0080`). #1155 (low) has its builder since 13:37Z. **Then PR 2 of #1107:** brief 2 is new (issuecomment-8186702043) and has Ben's go (issuecomment-8222733994).
   - **#1108** waits for #1107 and **#1139** (low, brief in its body; read again when #1107 is closed). Its own brief comes then (packet: issuecomment-8187032655), then his go.
   - **#1147** (medium, etl) is cut in two PRs, in its body: the record, then the use. Brief 1 and Ben's go by mid January; on `main` by 2027-02-28.
1. **This planner, first:**
   - **Ben's review of the dates that hold work** (2026-12-30): PR #1100 and #551 brief 3 are weighed in #558 issuecomment-8222777462. **Left:** the table of every such date on #884, his two answers by button (PR #1100's date; the place of #551 brief 3), then the texts that state the freeze too widely. Until he answers no date moves and nothing is dispatched or merged on a changed one. From now on a date that holds work is a question of its own; where that rule goes is proposed to him, not written.
   - **#864, the bylaws:** the draft (issuecomment-8126832893) is read and holds every answer of Ben's (issuecomment-8164305769). Left: the theme (14, the commissioners pick), Fantrax's price for 2027-28 (the champion's prize is $510 at a fee of $125), the hours of the night clock, part C. **#1113** waits for the other commissioner's answers, which Ben asks for (his queue): put them in its table.
   - **The Dispersal Draft's offer to the league:** the last day to join is 2027-02-28, and the calendar is not live before that. On 2027-01-08, after the playoffs, put a queue entry with the text to post (two teams of one division; join privately; a new owner chooses; #864 issuecomment-8163295786).
   - **The calendar.** #1111 (database, medium, etl) has its brief and **Ben's go** (issuecomment-8165348121); its turn is after PR #1100, #1109 and #1147 PR 1; on `main` by 2027-04-01. #1112 (page and form, medium, app; after #1111 and #1108; live by 2027-04-15) has no brief and no go.
   - **#1166** (medium, etl; the last owner steps that need the database password get a button): Ben's go is given, no date, before #906. With it, this planner's own line in its role file (a one-off stays on the PC).
   - **#1106** (medium, etl; a decision that the run refuses says so on the review page): no go. Its brief after #1045; by 2027-05-01. Ben took the last row back (its issuecomment-8160416484).
   - **#953:** Ben's two starts are in his queue. dff-etl-manager reads the published table after them; #954 waits for the result.
   - **#1045, #790:** no run has applied a dynasty decision yet (its count goes on #1040, which is closed). Once one does, Ben is asked for #1045 before the weekly pull that follows, and for #790 again.
   - **PR #1100** (#558 brief 5, head `343d183`) is Green, reviewed and read (no breach); it merges from 2027-01-08 on Ben's word. It conflicts with `main` since 2026-12-29 and needs `main` taken in, then a new proof. **#1109** (low) takes its leftovers: the first ticket on `scripts/run_pipeline.py` after it, on `main` by 2027-01-31. **#1115** (medium; where a bought Reinvestment Tier is recorded: settled, in its body) has no brief and no go; after #1111, on `main` by 2027-06-01.
   - **#1080:** no import in Fantrax; Ben makes the changes by hand (issuecomment-8127192875). Nothing before 2027-02-01.
   - **The board** (`tools/board.py` of the central checkout, board 2; `items --limit 1000` gives every card).
   a. **#1006, the button on GitHub:** PR #1161 is merged (`7aa6a20`). **Ben's once-only steps are in his queue** (the private repository, the App's access; the App's page asks him to confirm that it is him). **Next here, once he has ticked it:** a second short entry, download the two files, drag them in, start `count-hand-load`. Fantrax's page is the league's `transactions/history`, views `CLAIM_DROP` and `TRADE`; its download button is on no ticket, so ask Ben for it or word it openly. The first store waits for 4i and for #1165 (low, with the etl lane). After the first count: give the team ids with him.
   b. **#1004** (medium, after #963) has no go: ask once #963 is near.
2. **The app lane's order:** #1155 (in work), #1107 PR 2 (go given), PR 3, #1139, #1108, #1112. **#1164** (looking at GM Desk as any owner or commissioner becomes the standard; Ben's words) has `Tier: unset`: tier, lane, milestone and text are this planner's, and one question for Ben stands in its body.
3. **#1072** (the hand load settles inferred moves, at the switch) is held for the score of #551; its brief is written when the hold ends.
4. **The planner's own work, in order:**
   a. **#663 and #664 are split,** each in a database half (`lane:etl`) and a page half (#1024, #1025; `lane:app`), all medium (#663 issuecomment-8098447924, #664 issuecomment-8098611223). All four are held for one go of Ben's, asked once the etl lane's work for 2027-03-01 is on `main`; the planner's ADR-0026 amendment comes with it and names `shared.team_access_facts()` (the text is in #664's body).
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #523 near its turn (its dated half is #1055), and #473 briefs 11 to 13 after brief 7's rows exist (#677 is held for a second league).
   c. **#473:** brief 4b (#1056) is merged with two empty tables, and snaps count from 2013 on (#1056 issuecomment-8165987671); the same year in `02j` is #1130; **#1125** (low, Ben's go) puts 01h and 02i into the Daily Run, which fills them. Of brief 10 the steps of 7 and 9 are left. Then #522 (item 0; its counts go to Ben with the two questions in its body), then #523 (its row of `04e` is Ben's question). #1055, the crosswalk, waits for neither: on `main` by 2027-06-01, no go yet.
   d. **#116** needs its briefs and a place in the order; its question for Ben (the `ACTIVE` check) is due: #522's PR #1153 is on `main`. #93 is held until February.
   e. **The shared standard** is in force (tools `docs/work-standard.md`, tools #487). Ready is this planner's column. No `held` comes off a ticket that waits for another one or for its turn on a file until the dispatch rules read those.
   f. **#429, the first hand load,** goes through #1006's button. Three team names need Ben's team id. #551's switch stands on the load. F4 of #879 (should a load survive a held Chain) goes to Ben with the decision of i.
   g. **#1133** (the sign-in lines of the rule text) waits for #996.
   g2. **The builders' settings file** gains three read-only Microsoft Learn tools (Ben's yes: #564 issuecomment-8188329561). Ben writes the file: put the exact text in his queue with the next change it needs, or before the first brief that asks for `/microsoft-docs`.
   g4. **The end of a lane** (#884 issuecomment-8185980538, from dff-docs-manager): who takes its open items. The text is proposed there, for the next change of "Lanes" in `GOAL-RUN.md`.
   h. **#551:** briefs 3, 4 (lines: issuecomment-8124975929) and 5 have their go and their turn.
   i. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673; it takes `main` in first, for the root `CLAUDE.md`): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918). Ben uses By Milestone and the Milestones page. Left to settle by button once he has seen #981's age line in a weekly digest: is that enough, or does he want a page?
   l. **The source checks:** #463, one run over five sites (its body; no go; after #491; built by 2027-04-15, Ben's run in May 2027).
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day (#564 issuecomment-7239843007): the Tools planner says on #564 whether a fix is left; only then ask Ben for the day. A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Three lanes, no fallback (Ben, 2026-12-26). The order and its reasons: #884 issuecomment-8046088876, with the additions of issuecomment-8070080540, issuecomment-8092449588 and issuecomment-8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #522 (PR #1153 merged; open until a Daily Run has printed its counts); #1125 (merged, `55021d0`; open until the Daily Run of 2026-12-30 has filled its two tables); #558 brief 5 (PR #1100; merges from 2027-01-08); #1079 (its 6 rows are gone; open for the next Close Day's draft years); #1060 (open for the start times, from 2027-01-10); #394 (merged; open until a Daily Run has published the pick owners); #953 (waits for Ben's two starts); #1006 (merged; Ben's steps); #1165 (low, the left-out rows) | #1135 (low) after #1125's proof, by 2027-02-15; #954 after #953 | The two turns are ruled in #884 issuecomment-8120512475. On `run_pipeline.py`, one at a time: PR #1100, then #1109 (low), #1147 PR 1 (medium, no go; by 2027-02-28), #1111 (medium, go given; #884 issuecomment-8165179531), #551 briefs 3 to 5 (go given at its turn; its issuecomment-8097036284), #1041 (low, NFL data on a day when Fantrax fails) with #1130 (low), #719 with #720 (Ben's go), #981 (go given; its six questions are answered, issuecomment-8124820177), then #996 (what PR #993 leaves in the runner; no go yet; the six advisories of PR #993 ride there). #963 (go given; after PR #1100, since both change `etl_checks.py`; no brief; by 2027-02-28). #1128 (low; after PR #1100, by 2027-03-01). #484, with #997 riding (low). #1045 (medium, no go; nothing in front of it, and before #484). #1106 (medium, no go; after #1045). #1115 (medium, no go; after #1111; by 2027-06-01). #790 (no go). #391 after that chain, then #392, #393 (above) and #906 (held until #392). #523, after #522 (by 2027-02-15). #1055 (medium, no go; by 2027-06-01). #93 (February). #1004 (after #963; no go). #393, then #566 (both by 2027-06-01; no go). #1038 (held for the vote), #1039 (held for a takeover), #663, then #664 (after the work for 2027-03-01; no go yet). #403 (July). Held: #1072 (the score of #551), #1075 (the grill of #560), #111 (after #523), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473 brief 7). No order yet: #116, #407, #430, #491, then #463, #475, #476, #676 |
| app | #1107 PR 2 (brief and go: issuecomment-8222733994) | none | #1155 (low, after #1107 PR 1). #1139 (low), #1108, #1112. #1024 (after #663 and #1107), then #1025 (after #664), then #665. #869 (held until 2027-03-01, no go). #398 (after the talk #407). #875 (held until February; its list holds the first looks in Discord). #477 (held) |
| docs | #1140 (PR #1162) | none | #1163 (held; after 2027-03-01). #1133 (after #996). #864 (above). #1113 (the other commissioner). #673 (4j). #746. #1131 (parked). Standing: #237, #564, #884, #918 |

Parked: 10 tickets, `held` since 2026-12-26, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket.

### Waiting

**On Ben, in the queue,** `Session: eb0b5171-6f6d-441c-b619-380f3208e171`. Actions: "Make the private place for the monthly Fantrax files: two pages on GitHub, once" (#1006); "Ask the other commissioner which values were meant: five places where the bylaws and Fantrax differ" (#1113); "Take the three removed sources out of the published rookie rankings: two starts in one sitting" (#953; after a Daily Run with a green mark).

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
| Two weeks after #1060's merge | The start times of the daily run, in the table's form. |
| January 2027, after the regular season | Does DraftSharks still serve the rest-of-season and redraft boards? If one is gone: #413 issuecomment-8004970911. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| By 2027-01-31 | #558 brief 5 is on `main`: Fantrax can renew the league on any day in February. |
| 2027-01-08 | The queue entry with the Dispersal Draft's offer to the league (Next, item 1). |
| 2027-03-01 | Ask Ben for the result: is a Dispersal Draft held in May (#1038, two months of work), or does a new owner take the team over (#1039)? |
| By 2027-06-01 | #393 and #566 are on `main`: the Rookie Draft starts in June. |
| 2027-02-01 | #1080: ask Ben once how the about 1,100 contract changes of March are made, with that day's count. |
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

- 2026-12-30, Ben: the player table of the team page, by a draft he clicked, and the go for brief 2 (#1107 issuecomment-8222733994); a button for each of the rare owner steps (#1166 issuecomment-8222733996).
- 2026-12-30, Ben: one ticket for five ADRs, after the work for 2027-03-01, 0016 and 0019 first (#1163).
- 2026-12-30, Ben: the monthly hand load is a button on GitHub (#1006 issuecomment-8221562333); ADR texts go to their natural home (#1140 issuecomment-8221728723); the old skill copy is deleted (#1149).
- 2026-12-30, Ben: the link "← All leagues" stays while the portal is down (#1154 issuecomment-8220894959).
- 2026-12-29, Ben: every session saved for the evening corrects and pushes its state file when a message changes a fact (tools #427 issuecomment-8192695097).
- 2026-12-29, Ben: a chat works on after the app's compact until 300K (tools #628); #1148's plan (its issuecomment-8189705524); a team's key (#1147 issuecomment-8189596323).
- 2026-12-29, Ben: #1140's two PRs of rule text (its issuecomment-8187837976); the go for #522 (its issuecomment-8187837390).
- 2026-12-29, Ben: the go for #1107's three PRs, and his answers on the page (its issuecomment-8186806740 and issuecomment-8186612536); what a decision does (#560 issuecomment-8186613117).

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
- A merged branch behind its PR's head goes by `closeout.py`; a typed delete is refused, and stays so (tools #215). The git guard reads a command's text, so a push goes in a call of its own that does not hold the word main, and a search for text that looks like a git command goes through the search tool.
- A body file for GitHub is LF. A command written for Ben is run against the real files first.
- The run tests of `scripts/run_pipeline.py` need a git repository with a commit: the gsis put-back reads git's `HEAD`.
- 2027-28 starts on 2027-03-01.

**The start line** stands in the role file.
