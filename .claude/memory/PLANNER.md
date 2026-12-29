# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-29, 12:40Z, session 2e861b83-40c9-496d-9cdd-55a5d205b602. Not compacted. **Prepared at the size alarm** (301K), during the day: Ben types the two lines. No question is open in the chat and no background run is left. All three managers work; none is prepared. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). Current block: 115 lines, about 17993 bytes.

### Next (in order)

0. **First: the brief of #1107** (Ben, by button, 2026-12-29: Team page first; its issuecomment-8185777121). Start from the packet, its issuecomment-8165522836, section 4: settle with Ben, by button, where an owner of two teams lands, which set of players counts (contract or all), whether All Minor and Expiring stay, and where a move's reason goes. The drawing is the private artifact 5156901e-cfa3-4646-97a0-136a91029880, `project/Team.dc.html` and `project/TeamOpen.dc.html` (read with `read_file`). Then the briefs per PR, then his go.
   - **Resets are done.** The docs lane stood still on two holds that named no harm, this planner's fault, and Ben asked about it: at every check-in read each wait of a lane that has nothing ready. dff-docs-manager works on #633's last PR now.
   - **#895:** Ben's go is asked in his queue. On (a): move it to Ready once #633 is closed, and tell dff-docs-manager.
   - **#1131 is parked** (Ben: no focus on new developers; its issuecomment-8185703449).
1. **This planner, first:**
   - **#864, the bylaws:** the draft (issuecomment-8126832893) is read and holds every answer of Ben's (issuecomment-8164305769). Left: the theme (14, the commissioners pick), Fantrax's price for 2027-28 (the champion's prize is $510 at a fee of $125), the hours of the night clock, part C. **#1113** waits for the other commissioner's answers, which Ben asks for (his queue): put them in its table.
   - **The Dispersal Draft's offer to the league:** the last day to join is 2027-02-28, and the calendar is not live before that. On 2027-01-08, after the playoffs, put a queue entry with the text to post (two teams of one division; join privately; a new owner chooses; #864 issuecomment-8163295786).
   - **GM Desk.** #999 PR 2 is being built; Ben sees it before its merge question. #1126 (low; when the sign-in could not be checked) has its brief and comes right after it: read the brief again then, since PR 2 changes the front page.
   - **#1107** (the page per team, high): item 0. **#1108** (Trade-Bud, medium) has no brief and no go: write it once #999 PR 2 is on `main`.
   - **The calendar.** #1111 (database, medium, etl) has its brief and **Ben's go** (issuecomment-8165348121); its turn is after #1125, PR #1100, #1109 and #394 PR 2; on `main` by 2027-04-01. #1112 (page and form, medium, app; after #1111 and #1108; live by 2027-04-15) has no brief and no go.
   - **#1106** (medium, etl; a decision that the run refuses says so on the review page): no go. Its brief after #1045; by 2027-05-01. Ben took the last row back (its issuecomment-8160416484).
   - **#953:** Ben's two starts are in his queue. dff-etl-manager reads the published table after them; #954 waits for the result.
   - **#1045, #790:** no run has applied a dynasty decision yet (its count goes on #1040, which is closed). Once one does, Ben is asked for #1045 before the weekly pull that follows, and for #790 again.
   - **PR #1100** (#558 brief 5, head `343d183`) is Green, reviewed and read (no breach); it merges from 2027-01-08 on Ben's word. **#1109** (low) takes its leftovers: the first ticket on `scripts/run_pipeline.py` after it, on `main` by 2027-01-31. **#1115** (medium; where a bought Reinvestment Tier is recorded: settled, in its body) has no brief and no go; after #1111, on `main` by 2027-06-01.
   - **#1080:** no import in Fantrax; Ben makes the changes by hand (issuecomment-8127192875). Nothing before 2027-02-01.
   - **The board** (`tools/board.py` of the central checkout, board 2; `items --limit 1000` gives every card).
   a. **#1006:** Ben's login step and first count are in his queue. On his counts: post them on #1006, give the team ids with him, then the store step waits for 4i.
   b. **#1004** (medium, after #963) has no go: ask once #963 is near. **#592** (low) needs a go only if it has not started by 2027-01-18.
   c. **A later text PR,** after #394's PR 2: ADR-0008's line on the Chain `future_picks`; the four advisories on ADR-0026 (PR #1114 issuecomment-8160535560); `CONTRIBUTING.md:120-121`, where the staged path is now checked against the tables being published (F3, #1120); the role file's "one question at a time", now rounds of up to four (#1119). Only the first of these needs #394's PR 2: make the PR sooner, right after #895, with `cap-ledger-auditor.md:49` (the section of `CLAUDE.md` that moves) and `CONTRIBUTING.md:43` (`CLAUDE.md` in any folder).
2. **The app lane's order:** #964 (live; closes once Ben has looked at the page, dff-app-manager's entry in his queue), #999 PR 2, #1126, #1107, #1108, #1112.
3. **#1072** (the hand load settles inferred moves, at the switch) is held for the score of #551; its brief is written when the hold ends.
4. **The planner's own work, in order:**
   a. **#663 and #664 are split,** each in a database half (`lane:etl`) and a page half (#1024, #1025; `lane:app`), all medium (#663 issuecomment-8098447924, #664 issuecomment-8098611223). All four are held for one go of Ben's, asked once the etl lane's work for 2027-03-01 is on `main`; the planner's ADR-0026 amendment comes with it and names `shared.team_access_facts()` (the text is in #664's body).
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #523 near its turn (its dated half is #1055), and #473 briefs 11 to 13 after brief 7's rows exist (#677 is held for a second league).
   c. **#473:** brief 4b (#1056) is merged with two empty tables, and snaps count from 2013 on (#1056 issuecomment-8165987671); the same year in `02j` is #1130; **#1125** (low, Ben's go) puts 01h and 02i into the Daily Run, which fills them. Of brief 10 the steps of 7 and 9 are left. Then #522 (its team bar is Ben's question, on the shadow's counts, with the gate for the season of 2027-28: its issuecomment-8164240596), then #523 (its row of `04e` is Ben's question). #1055, the crosswalk, waits for neither: on `main` by 2027-06-01, no go yet.
   d. **#116** needs its briefs and a place in the order; its question for Ben (the `ACTIVE` check) is asked once #522 is on `main`. #93 is held until February.
   e. **The shared standard** is in force (tools `docs/work-standard.md`, tools #487). Ready is this planner's column. No `held` comes off a ticket that waits for another one or for its turn on a file until the dispatch rules read those.
   f. **#429, the first hand load,** goes through #1006, on Ben's PC. Three team names need Ben's team id. #551's switch stands on the load. F4 of #879 (should a load survive a held Chain) goes to Ben with the decision of i.
   g. **#633** closes with dff-docs-manager's PR (issuecomment-8185730762); its sign-in lines went to #1133, blocked by #996. **#895** (medium) comes after it and before #1107.
   h. **#551:** briefs 3, 4 (lines: issuecomment-8124975929) and 5 have their go and their turn.
   i. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918). Ben uses By Milestone and the Milestones page. Left to settle by button once he has seen #981's age line in a weekly digest: is that enough, or does he want a page?
   l. **The source checks:** #463, one run over five sites (its body; no go; after #491; built by 2027-04-15, Ben's run in May 2027).
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Three lanes, no fallback (Ben, 2026-12-26). The order and its reasons: #884 issuecomment-8046088876, with the additions of issuecomment-8070080540, issuecomment-8092449588 and issuecomment-8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #1125 (builder `e1125-baseline-chain`, dispatched 2026-12-29; its merge needs Ben's word); #558 brief 5 (PR #1100; merges from 2027-01-08); #1079 (its 6 rows are gone; open for the next Close Day's draft years); #1060 (open for the start times, from 2027-01-10); #394 (PR 2 below); #953 (waits for Ben's two starts); #1006 (merged, `6c6a7dc`; open until Ben's first count); #988 (merged; open until a daily run publishes `nflverse`) | #954 after #953 | The two turns are ruled in #884 issuecomment-8120512475. On `run_pipeline.py`, one at a time: #1125, while PR #1100 waits (#884 issuecomment-8149144881; #1125 goes after #1109 if it is not Green by 2027-01-07); then #1109 (low), #394 PR 2 (daily, go given), #1111 (medium, go given; #884 issuecomment-8165179531), #551 briefs 3 to 5 (go given at its turn; its issuecomment-8097036284), #1041 (low, NFL data on a day when Fantrax fails) with #1130 (low), #719 with #720 (Ben's go), #981 (go given; its six questions are answered, issuecomment-8124820177), then #996 (what PR #993 leaves in the runner; no go yet; the six advisories of PR #993 ride there). #963 (go given; nothing in front of it, by 2027-02-28). #1128 (low; after PR #1100, by 2027-03-01). #484, with #997 riding (low). #1045 (medium, no go; nothing in front of it, and before #484). #1106 (medium, no go; after #1045). #1115 (medium, no go; after #1111; by 2027-06-01). #790 (no go). #391 after that chain, then #392, #393 (above) and #906 (held until #392). #522 (free now); after #1125 (both by 2027-02-15): #523. #1055 (medium, no go; by 2027-06-01). #93 (February). #1004 (after #963; no go). #393, then #566 (both by 2027-06-01; no go). #1038 (held for the vote), #1039 (held for a takeover), #663, then #664 (after the work for 2027-03-01; no go yet). #592 (low, no go needed to 2027-01-18; nothing in front of it; before 2027-03-01). #965 (once #964 is live). #403 (July). Held: #1072 (the score of #551), #1075 (the grill of #560), #111 (after #523), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473 brief 7). No order yet: #116, #407, #430, #491, then #463, #475, #476, #676 |
| app | #999 PR 2 (dispatched 2026-12-29); #964 (live; open for Ben's look) | #1126 (low; after #999 PR 2), #1107, #1108, #1112. #966 (after #965). #1024 (after #663 and #1107), then #1025 (after #664), then #665. #869 (held until 2027-03-01, no go). #398 (after the talk #407). #875 (held until February; its list holds the first looks in Discord). #477 (held) |
| docs | #633, its last PR (dff-docs-manager's own; Ben's word) | none | #895 after #633 (medium, Ben's go). #1133 (after #996). #864 (above). #1113 (the other commissioner). #673 (4j). #746. #1131 (parked). Standing: #237, #564, #884, #918 |

Parked: 10 tickets, `held` since 2026-12-26, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket.

### Waiting

**On Ben, in the queue,** `Session: 2e861b83-40c9-496d-9cdd-55a5d205b602`. Decision: "May a builder move the folder rules out of CLAUDE.md into their folders?" (#895). Actions: "Ask the other commissioner which values were meant: five places where the bylaws and Fantrax differ" (#1113); "Take the three removed sources out of the published rookie rankings: two starts in one sitting" (#953); "Give the PC its database login back, then run the first count of the monthly load" (#1006).

**On Ben, by hand:** for the bylaws: the theme, the hours of the night clock, and whether Fantrax takes a salary under $2M (#864 issuecomment-8100020661); the league notice about the bot's downtime; PR #865 to SpunkyLlama (4j).

**On others.** The Tools planner takes this planner's three answers (tools #212 issuecomment-8094400203, #486 issuecomment-8094400570, PR #480 issuecomment-8094400878) to Ben.

### Peers

Send to the `local_...` id; a clear keeps it.

- dff-docs-manager (docs, and the shared jobs; until 2026-12-26 dff-builder-manager): local_fd87506e-7690-4e1f-ae83-0d6c84f5b025.
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0.
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc.
- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03.
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4.
- tools-owner-queue-manager: local_cebbdac0-e37f-4974-91ef-046c7178ad30.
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
| February 2027 | #875, the bot's host, by button; #93's dead-man's switch. |
| 2027-02-15 | Has one load gone through by #1006's command? The rollover needs one on or after 2027-03-01. |
| Before 2027-03-01 | #558, #963 and #1128 are live. From that day a rollover needs the hand load (#557 issuecomment-7997688675). |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). When it closes: the ticket for the third season on Contracts and the overview, and #1075 (its last two comments). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | #749. The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| Before any baseball build | The #678 grill. |
| With Ben, no date | The #407 grill (point-in-time injury); #864 (bylaws and money). |

### Decided since the last merged state PR

- 2026-12-29, Ben: no focus on new developers, #1131 is parked (its issuecomment-8185703449). dff-planner: #633's last PR goes before #996, and #895 before PR #865 (#633 issuecomment-8185730762).
- 2026-12-29, Ben: the project board stays private, and he invites each developer as a reader (#1131 issuecomment-8185420490). dff-planner: no index on `fact_scored_season_stat.category_id` (#1125 issuecomment-8185400982).
- 2026-12-28, dff-planner: the games rule counts snaps from 2013 on, since nflverse's file for 2012 is empty; no number changes (#1056 issuecomment-8165987671, #1130).
- 2026-12-28, Ben: the go for #1111 (its issuecomment-8165348121). dff-planner: its nine open points (the table in its body) and #1126's banner text and place (#884 issuecomment-8165179531).
- 2026-12-28, Ben: the scored history goes live in two steps, #1056 and #1125, and the bar on our own points is tighter: 95% of players within 0.5 points plus 2%, each position within 1% (PR #1121 issuecomment-8164239857).
- 2026-12-28, Ben: the rest of the 2027-28 bylaws: the Dispersal Draft, a new owner's choice, a week over the cap, the draft clock, cut day and the auction (#864 issuecomment-8163295786, issuecomment-8163525346).
- 2026-12-28, dff-planner: Fantrax pays a tackle with an assist as a solo tackle (#1056 issuecomment-8162273315).
- 2026-12-28, Ben: the money of the 2027-28 bylaws, the tiers and the Amnesty; he records a bought tier on GitHub (#864, the three comments from issuecomment-8161438187; #1115, #1039).
- 2026-12-28, Ben: the league's dates (#1111 issuecomment-8160389175); the cap is $300M, and Fantrax's scoring and waiver days hold for now (#864 issuecomment-8160389204, #1113).
- 2026-12-28, Ben: the go for the banner (#1065 issuecomment-8159297793) and for the overview (#999 issuecomment-8159298491), each shown to him before the merge; GM Desk is one app with a page per team, and Trade-Bud names no winner (#1065 issuecomment-8150613719, issuecomment-8151264000).
- 2026-12-28, Ben: how lotto balls become the draft order, every ball in the draw (#864 issuecomment-8149388219, issuecomment-8150647777).
- 2026-12-28, dff-planner: a run that cannot tell Fantrax's season withholds `fantrax_core` and is red (PR #1100 issuecomment-8150908156); brief 7 of #551 keeps its guard (#551 issuecomment-8150516564); the autumn deadlines go to #560 (#864 issuecomment-8149116143).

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
