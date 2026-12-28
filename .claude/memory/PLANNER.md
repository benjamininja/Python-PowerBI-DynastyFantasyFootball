# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-28, 20:40Z, session 75096b7a-9109-4264-b8d8-134bb5a17f45. Not compacted. **Prepared, at the size alarm** (300K). No question is open in the chat and no background run is left. dff-etl-manager and dff-app-manager were reset at 20:28Z; dff-docs-manager was at work and not prepared, so not reset. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). Current block: 106 lines, about 17844 bytes. Read list: about 39500 bytes.

### Next (in order)

1. **This planner, first:**
   - **#864, the bylaws:** Ben has answered every point of part A but the theme (14), which the commissioners pick (issuecomment-8163295786, issuecomment-8163525346). dff-docs-manager puts the answers into the draft (issuecomment-8126832893); then read it once against those two comments. Left: Fantrax's price for 2027-28 (the champion's prize is $510 at a fee of $125), the hours of the night clock, the theme. **#1113** waits for the other commissioner's answers, which Ben asks for (his queue): put them in its table.
   - **The Dispersal Draft's offer to the league:** the last day to join is 2027-02-28, and the calendar is not live before that. On 2027-01-08, after the playoffs, put a queue entry with the text to post (two teams of one division; join privately; a new owner chooses; #864 issuecomment-8163295786).
   - **GM Desk.** #1065 is at work (builder a1065-banner); Ben sees the three pages before its merge question. Then #999 PR 2. Both have his go.
   - **#1107 (the page per team, high) and #1108 (Trade-Bud, medium)** have no brief and no go. Write #1107's brief once #1065 is on `main`, #1108's once #999 PR 2 is, then ask Ben for each. The form of Fantrax's two addresses, and what is not known of it: #1107 issuecomment-8160389205.
   - **The calendar** (#1111 issuecomment-8160389175; the summer's rule is in its body): ADR-0026 has it (PR #1114, `a50e4ec`). #1111 (database, medium, etl; its turn on `docs/data_model.yml` after #1056; on `main` by 2027-04-01) waits for dff-docs-manager's pre-flight read, asked by 2027-01-08 (its issuecomment-8161583726): write the brief from it, with the two points of issuecomment-8161294949, then ask Ben for the go. #1112 (page and form, medium, app; after #1111 and #1108; live by 2027-04-15) has no brief and no go.
   - **#1106** (medium, etl; a decision that the run refuses says so on the review page): no go. Its brief after #1045; by 2027-05-01. Ben took the last row back (its issuecomment-8160416484).
   - **#953:** Ben's two starts are in his queue. Any day after that day's Daily Run will do; never in one sitting with #1006's steps. dff-etl-manager reads the published table after them; #954 waits for the result.
   - **#1045, #790, #1040:** no run has applied a dynasty decision yet. Once one does, Ben is asked for #1045 before the weekly pull that follows, and for #790 again.
   - **PR #1100** (#558 brief 5, head `343d183`) is Green, reviewed and read (no breach); it merges from 2027-01-08 on Ben's word. **#1109** (low) takes its leftovers: the first ticket on `scripts/run_pipeline.py` after it, on `main` by 2027-01-31. **#1115** (medium; where a bought Reinvestment Tier is recorded: settled, in its body) has no brief and no go; after #1111, on `main` by 2027-06-01.
   - **#1080:** no import in Fantrax; Ben makes the changes by hand (issuecomment-8127192875). Nothing before 2027-02-01.
   - **The board** (`tools/board.py` of the central checkout, board 2; its `items` gives 100 of 321 cards, so read a card with `status`).
   a. **#1006:** Ben's login step and first count are in his queue. On his counts: post them on #1006, give the team ids with him, then the store step waits for 4i.
   b. **#1004** (medium, after #963) has no go: ask once #963 is near. **#592** (low) needs a go only if it has not started by 2027-01-18.
   c. **A later text PR,** after #394's PR 2: ADR-0008's line on the Chain `future_picks`; the four advisories on ADR-0026 (PR #1114 issuecomment-8160535560); `CONTRIBUTING.md:120-121`, where the staged path is now checked against the tables being published (F3, #1120); the role file's "one question at a time", now rounds of up to four (#1119). Nothing else waits for it.
2. **The app lane's order:** #964 (live; closes once Ben has looked at the page, dff-app-manager's entry in his queue), #1065, #999 PR 2, #1107, #1108, #1112.
3. **#1072** (the hand load settles inferred moves, at the switch) is held for the score of #551; its brief is written when the hold ends.
4. **The planner's own work, in order:**
   a. **#663 and #664 are split,** each in a database half (`lane:etl`) and a page half (#1024, #1025; `lane:app`), all medium (#663 issuecomment-8098447924, #664 issuecomment-8098611223). All four are held for one go of Ben's, asked once the etl lane's work for 2027-03-01 is on `main`; the planner's ADR-0026 amendment comes with it and names `shared.team_access_facts()` (the text is in #664's body).
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #523 near its turn (its dated half is #1055), and #473 briefs 11 to 13 after brief 7's rows exist (#677 is held for a second league).
   c. **#473:** brief 4 is two PRs now, 4a and 4b (its issuecomment-8097786273), with Ben's go (issuecomment-8097917533). 4a is merged (`de64674`); its first Daily Run is right (#473 issuecomment-8126402865). On 4b's figures: whether the bar tightens goes to Ben (issuecomment-7243906914), and a solo-tackle map line may come to the planner. 4b is #1056, PR #1121: the map line of solo tackles changes there before the merge question (#1056 issuecomment-8162273315). Expected then: 97.9% exact, 98.3% inside the bar; with those figures Ben gets the question on the bar. Brief 10 takes that comment's last two points. Then #522 (its team bar is Ben's question, on the shadow's counts), then #523 (its row of `04e` is Ben's question). #1055, the crosswalk, waits for neither: on `main` by 2027-06-01, no go yet.
   d. **#116** needs its briefs and a place in the order; its question for Ben (the `ACTIVE` check) is asked once #522 is on `main`. #93 is held until February.
   e. **The shared standard** is in force (tools `docs/work-standard.md`, tools #487). Kinds, milestones and labels are done (`tier:unset` exists here since 2026-12-27). Ready is this planner's column. No `held` comes off a ticket that waits for another one or for its turn on a file until the dispatch rules read those.
   f. **#429, the first hand load,** goes through #1006, on Ben's PC. Two fresh downloads of 2026-12-26 are in Ben's folder; three team names need his team id. #551's switch stands on the load. F4 of #879 (should a load survive a held Chain) goes to Ben with the decision of i.
   g. **#633** closes once dff-docs-manager has its `GOAL-RUN.md` lines in (the text: #633 issuecomment-8098202454). #895 waits for PR #865, which changes `CLAUDE.md` too. The trim of "Lanes" that makes the room is proposed (#633 issuecomment-8123239582) and rides in the same PR.
   h. **#551:** brief 2 is merged (`4563c66`), the record too (PR #1073). Briefs 3, 4 (lines: issuecomment-8124975929) and 5 have their go and their turn.
   i. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918). Ben uses By Milestone and the Milestones page. Left to settle by button, once #981's age line has stood in a weekly digest that he has seen: is that enough, or does he want a page?
   l. **The source checks:** #454 is closed; its C1 is in #463, one run over five sites (its body; no go; after #491; built by 2027-04-15, Ben's run in May 2027).
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Three lanes, no fallback (Ben, 2026-12-26). The order and its reasons: #884 issuecomment-8046088876, with the additions of issuecomment-8070080540, issuecomment-8092449588 and issuecomment-8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #1056 (PR #1121, builder e1056-scored-seasons); #558 brief 5 (PR #1100; merges from 2027-01-08); #1079 (its 6 rows are gone; open for the next Close Day's draft years); #1060 (PR #1067 is merged; open for the start times, from 2027-01-10); #1040 (merged; waits for a run that applies a dynasty decision); #394 (PR 1 is merged and its first run is right; PR 2 below); #953 (waits for Ben's two starts); #1006 (merged, `6c6a7dc`; open until Ben's first count); #988 (merged; open until a daily run publishes `nflverse`) | #1120 (low; builder e683-commit-data; Ready), then #954 after #953 | The two turns are ruled in #884 issuecomment-8120512475. On `run_pipeline.py`, one at a time: #1120 (low), while PR #1100 waits (#884 issuecomment-8149144881); then #1109 (low), #394 PR 2 (daily, go given), #551 briefs 3 to 5 (go given at its turn; its issuecomment-8097036284), #1041 (low, NFL data on a day when Fantrax fails), #719 with #720 (Ben's go), #981 (go given; its six questions are answered, issuecomment-8124820177), then #996 (what PR #993 leaves in the runner; no go yet; the six advisories of PR #993 ride there). #963 (go given; after #558 brief 4). #484, with #997 riding (low). #1045 (medium, no go; before #484 when both are free: #884 issuecomment-8123246224). #1106 (medium, no go; after #1045). #1111 (medium, no go; after #1056; by 2027-04-01), then #1115 (medium, no go; by 2027-06-01). #790 (no go). #391 after that chain, then #392, #393 (above) and #906 (held until #392). After #1056 (by 2027-02-15): #522, then #523. #1055 (medium, no go; by 2027-06-01). #93 (February). #553 (go given 2026-12-26; before 2027-03-01), #1004 (after #963; no go). #393, then #566 (both by 2027-06-01; no go). #1038 (held for the vote), #1039 (held for a takeover), #663, then #664 (after the work for 2027-03-01; no go yet). #592 (low, no go needed to 2027-01-18; after #962's first publish, #553 and #980, never beside #1056; before 2027-03-01). #965 (once #964 is live). #403 (July). Held: #1072 (the score of #551), #1075 (the grill of #560), #111 (after #523), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473 brief 7). No order yet: #116, #407, #430, #491, then #463, #475, #476, #676 |
| app | #1065 (builder a1065-banner); #964 (live; open for Ben's look) | #999 PR 2 (go given), #1107, #1108, #1112. #966 (after #965). #1024 (after #663 and #1107), then #1025 (after #664), then #665. #869 (held until 2027-03-01, no go). #398 (after the talk #407). #875 (held until February; its list holds the first looks in Discord). #477 (held) |
| docs | #1116 (PR #1118, waits for Ben's word); #864's draft takes Ben's answers; the pre-flight read of #1111 | #1119 (low, after PR #1118) | #895 after PR #865 and #1116. #864 (above). #1113 (the other commissioner). #673 (4j). #746. #633 (4g). Standing: #237, #564, #884, #918 |

Parked: 10 tickets, `held` since 2026-12-26, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket. The maps #69, #151 and #162 are closed on Ben's word.

### Waiting

**On Ben, in the queue,** `Session: 75096b7a-9109-4264-b8d8-134bb5a17f45`. Actions: "Ask the other commissioner which values were meant: five places where the bylaws and Fantrax differ" (#1113); "Take the three removed sources out of the published rookie rankings: two starts in one sitting" (#953); "Give the PC its database login back, then run the first count of the monthly load" (#1006).

**On Ben, by hand:** for the bylaws: the theme, the hours of the night clock, and whether Fantrax takes a salary under $2M (#864 issuecomment-8100020661); the league notice about the bot's downtime; PR #865 to SpunkyLlama (4j); the store's team-name list, before the shadow load (#429 issuecomment-8046100429).

**On others.** The Tools planner has dynasty's answer on the skill `fantasy-football-python` (tools #585 issuecomment-8161510690): nothing to keep. It also takes this planner's three answers (tools #212 issuecomment-8094400203, #486 issuecomment-8094400570, PR #480 issuecomment-8094400878) to Ben.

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
| Before 2027-03-01 | #558, #963 and #553 are live (#968 is done). From that day a rollover needs the hand load (#557 issuecomment-7997688675). |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). When it closes: the ticket for the third season on Contracts and the overview, and #1075 (its last two comments). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | #749. The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| Before any baseball build | The #678 grill. |
| With Ben, no date | The #407 grill (point-in-time injury); #864 (bylaws and money). |

### Decided since the last merged state PR

- 2026-12-28, Ben: the rest of the 2027-28 bylaws: two teams make a Dispersal Draft, joined by February 28; a new owner chooses; over the cap means no points only; the draft clock stops for 8 hours a night; cut day and the auction follow a rule, and the calendar can move them; no "Deferrals" (#864 issuecomment-8163295786, issuecomment-8163525346).
- 2026-12-28, dff-planner: Fantrax pays a tackle with an assist as a solo tackle, so the map changes in PR #1121 (#1056 issuecomment-8162273315); #1119 and #1120 have tier and place; 4 IR slots, read from the rosters.
- 2026-12-28, Ben: the money of the 2027-28 bylaws: a $60 buy-in with a $4 credit that goes with the team; Sec. 15 stays; each tier once a season, at most $30M, until the auction starts; the 25% relief charged once; an Amnesty wipes that season's Dead Money, once a season; he records a bought tier on GitHub (#864, the three comments of that day from issuecomment-8161438187; #1115, #1039).
- 2026-12-28, Ben: the merge words for PR #1105 (its issuecomment-8160389212) and PR #1114 (#1111 issuecomment-8161294949).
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
