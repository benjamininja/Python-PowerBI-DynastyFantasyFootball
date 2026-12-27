# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-27, 14:20Z, session bb0b2a84-4291-49f6-922a-816d45155e19. At work, not prepared; not compacted. It restarted itself at about 14:07Z; dff-docs-manager sent the start line. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). The last accuracy pass was on 2026-12-26. No background command runs.

### Next (in order)

**The managers:** dff-docs-manager and dff-app-manager were reset at about 14:12Z and run. dff-etl-manager runs, not prepared at 14:15Z. Read `references/reset.md` again first. Reset one when it says that it is prepared and it has work; look at its chat (`list_events`) first, and send the start line two minutes after the clear. Send to the `local_...` id. No PR of the planner merges before PR #1036 is in (PR #1036 issuecomment-8122010547).

1. **First, in this order:**
   - **#1059, the local preview of GM Desk:** Ben's answer to the button in this chat. On a yes: its tier and brief (a small preview server with a pretend sign-in; nothing of it reaches the export), who edits with Ben, and which of his updates belong to #999, #964, #868 or #1050. His list goes on the ticket. dff-app-manager does not ask again (its issuecomment-8122290597).
   - **#790,** as soon as PR #1036 is in: see 4h.
   a. **#1006:** Ben's login step and first count are in his queue. On his counts: post them on #1006, give the team ids with him, then the store step waits for 4i.
   b. **#1004** (medium, after #963) has no go: ask once #963 is near. **#1045** (medium, after #1040 and #484) the same.
   c. The next text PR, once #394's PR 2 is in: ADR-0008's line on the Chain `future_picks`, and ADR-0009 line 43, which names a skill that is gone (PR #1051 issuecomment-8121437329); `docs/DATA-USE.md:78` (ADP has left the published files, #1044); the two lines on `reset.md` for the role files (#884 issuecomment-8122161886); the `CLAUDE.md` sentence of #868 issuecomment-8120667792.
2. **The app lane's order:** #998 is done (PR #1052, `b786e8a`); #1050 with #1058 riding in its PR is next; then #999's PR 1, then its PR 2 (go given: its issuecomment-8120730645); #1050 before #394's PR 2 (low, no go needed; in Ready since 2026-12-27); #868's PR 2 after PR #901 (medium; its brief: issuecomment-8121005411); #964 goes before #999 as soon as it can start. The drawing is Ben's private canvas "GM Desk overview page mock-up".
3. **The bodies that would mislead a builder:** done but for four (#918 issuecomment-8122375608). Left, by the table of #918 issuecomment-8122091730: #790 once PR #1036 is in; #869, #907 and #665 after #868's PR 2. None is dispatched before its rewrite.
4. **The planner's own work, in order:**
   a. **#663's design pass is done** (its issuecomment-8098447924): #663 is the database half (`lane:etl`, medium), #1024 the page half (`lane:app`, medium). Both are held for Ben's go, asked once the etl lane's work for 2027-03-01 is on `main`; the planner's ADR-0026 amendment comes with it. **#664 is split too** (its issuecomment-8098611223): #664 is the database half (`lane:etl`, medium), #1025 the page half (`lane:app`, medium). Both are held for the same go as #663; the same ADR-0026 amendment names `shared.team_access_facts()` (its text is in #664's body).
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #523 near its turn (its dated half is #1055), and #473 briefs 11 to 13 after brief 7's rows exist (#677 is held for a second league).
   c. **#473:** brief 4 is two PRs now, 4a and 4b (its issuecomment-8097786273), with Ben's go (issuecomment-8097917533). 4a is merged (`de64674`); its first Daily Run is 2026-12-27. On 4b's figures: whether the bar tightens goes to Ben (issuecomment-7243906914), and a solo-tackle map line may come to the planner. 4b is ticket #1056 now. Then #522 (its team bar is Ben's question, on the shadow's counts), then #523 (its row of `04e` is Ben's question). #1055, the crosswalk, waits for neither: on `main` by 2027-06-01, no go yet.
   d. **#116** needs its briefs and a place in the order; its question for Ben (the `ACTIVE` check) is asked once #522 is on `main`. #93 is held until February.
   e. **The shared standard** is in force (tools `docs/work-standard.md`, tools #487). The label `owner-led` is `human-led` here since 2026-12-26 (tools #487 issuecomment-8098300810). The kinds are judged (#884 issuecomment-8098809782); dff-docs-manager sets them. Dynasty's ten milestones are set and read back; the way back is #918 issuecomment-8095345556. The labels are done (#884 issuecomment-8096031844; the two old ones are deleted). Left is the board, which waits for tools #366; on it #953 stands in Done though it is open. No `held` comes off a ticket that waits for another one or for its turn on a file until the dispatch rules read those. Claims: an assignee is always a person; sessions assign nobody.
   f. **#429, the first hand load,** goes through #1006, on Ben's PC. Two fresh downloads of 2026-12-26 are in Ben's folder; three team names need his team id. #551's switch stands on the load. F4 of #879 (should a load survive a held Chain) goes to Ben with the decision of i.
   g. **#633** closes once dff-docs-manager has its `GOAL-RUN.md` lines in (the text: #633 issuecomment-8098202454). #895 waits for PR #865, which changes `CLAUDE.md` too, and PR #901. `GOAL-RUN.md`'s copies of the shared `references/lanes.md` can go too, but for the two points of tools PR #480 issuecomment-8094400878; its text is dff-docs-manager's, so it is proposed on a ticket.
   h. **#790,** once #789 is in: his go again (#789 issuecomment-8035215140). Its body holds the page's sentence now.
   i. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918).
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Three lanes, no fallback (Ben, 2026-12-26). Read ticket by ticket on 2026-12-24, 21:00Z; the changes since are in, to 2026-12-26, 16:35Z. The order and its reasons: #884 issuecomment-8046088876, with the additions of issuecomment-8070080540, issuecomment-8092449588 and issuecomment-8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #789 (PR #1036, open: F1 to F5 are closed; the sixth builder mends N1 by its issuecomment-8121631547, then the manager re-proves and asks Ben; it merges first, then PR #901 right after); #394 (PR 1 is merged and its first run is right; PR 2 below); #953 (the rows are deleted; closes with the next data PR); #559 PR 1's table is published (`36a63a1`); #1006 (merged, `6c6a7dc`; open until Ben's first count); #962 (PR #1016 is merged, `ab1cc4f`; open until the first Daily Run after it publishes the choices); #988 (merged; open until a daily run publishes `nflverse`) | #558 brief 3; #954 after #953 | The two turns are ruled in #884 issuecomment-8120512475. On `run_pipeline.py`, one at a time after #789: #559 PR 2 (as soon as PR #1036 and PR #901 are in), #558 brief 5, #394 PR 2 (daily, go given), #551 briefs 2 to 5 (7 in any free migration turn; go given at its turn: also after #559; its issuecomment-8097036284), #683 with #978 and #1041 (low, NFL data on a day when Fantrax fails), #719 with #720 (Ben's go), #981 (go given), then #996 (what PR #993 leaves in the runner; no go yet; the six advisories of PR #993 ride there). #980 (go given; PR #1043 has merged, so beside #558 brief 5). #963 (go given; after #559 and #558 brief 4). #484, with #997 riding (low). #1045 (medium, no go; after #1040 and #484). #790. #391 after that chain, then #392, #393 (above) and #906 (held until #392). #1056, brief 4b of #473 (medium, go given; after 4a's first Daily Run, #962, #559 PR 2 and #980; by 2027-02-15), then #522, then #523. #1055 (medium, no go; by 2027-06-01). #93 (February). #553 (go given 2026-12-26; after #559; before 2027-03-01), #1004 (after #963; no go). #393, then #566 (both by 2027-06-01; no go). #1038 (held for the vote), #1039 (held for a takeover), #1040 (go given 2026-12-27; right after PR #1036 and PR #901, no turn on `run_pipeline.py`). #663, then #664 (after the work for 2027-03-01; no go yet). #592 (after #962; before 2027-03-01, since it now takes the season's last day too; no go yet). #965 (once #964 is live). #403 (July). Held: #111 (after #523 and #789), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473 brief 7). No order yet: #116, #407, #430, #454 (the planner's C1 brief), #463, #475, #476, #491, #676 |
| app | PR #901 (#788, Green at `c4823af`, waits for PR #1036); nothing else | #1050 with #1058 in the same PR (both low; Ready), and #868's PR 2 after PR #901 (medium, go given), then #964 (go given; after #559 PR 2; live by 2027-02-15). PR #901 right after PR #1036, with a new security read. #999 (2; go given; after #998, gives way to #964). #966 (after #965). #1024 (after #663), then #1025 (after #664), then #665. #548 (a record; closes once #962 does; the live save is #1030, held). #1057 (Ben's and a commissioner's test of the review page, after #788 and #789: steps to his queue then). #869 (the folder move, after March 1). #398 (after the talk #407). #1059 (Ben's answer). #875 (held until February; its list holds the first looks in Discord). #477 (held) |
| docs | nothing (Ben's builder rule is merged: PR #1054, `5d60723`) | #1044 (go given) after #789; #895 after PR #901 and PR #865; #1053, the five journey pages (go given), after #788, #868 and #998 | #864 (Ben takes it up). #673 (4j). #746. #976 (4g). Standing: #237, #564, #884, #918 |

Parked: 10 tickets, `held` since 2026-12-26, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket. The maps #69, #151 and #162 are closed on Ben's word.

### Waiting

**On Ben, in the queue:** one action of this planner, "Give the PC its database login back, then run the first count of the monthly load" (#1006), `Session: bb0b2a84-4291-49f6-922a-816d45155e19`. The claim did not move it at the restart, so dff-docs-manager was asked at 14:14Z to put the new id in: look that it did.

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

- #663 is split in two, and its seven faults are mended (#663 issuecomment-8098447924).
- #664 is split in two; the count of choice rows stays as ADR-0026 decision 3 has it (#664 issuecomment-8098611223).
- `dim_choice_window` and the shrink Gate; new words for the ADR-0008 line of #962 (PR #1016 issuecomment-8098134893).
- #789: a refused decision's reason goes to the run log, its count to the digest (#789 issuecomment-8099101632).
- Ben's eight wait marks and seven closes are carried out (#918 issuecomment-8099102277); new: #1030, #1031, tools #518.
- The kinds of the doubtful tickets (#884 issuecomment-8098809782).
- The grill of #561: ten answers (its issuecomment-8099360282); it is closed, #393 and #566 are rewritten, #1038 and #1039 are new.
- PR #1028: every filter but All, and the search, read the whole roster (its issuecomment-8099256874).
- The `close_checks` line of `04p` goes to #558 brief 5 (#473 issuecomment-8099257360).
- #521: the published file without `adp` goes into PR #1037, by a small script, not by a looser Gate (issuecomment-8100231849).
- `dim_choice_window` leaves the shrink Gate in #559's PR 2; its body says so.
- 2026-12-27, Ben: go for #1029, #1031, #1044 and #1042 with three roles (#884 issuecomment-8120330517); #1040 is built, "Show it the next day" (its issuecomment-8120308642); both text PRs (#884 issuecomment-8120374810).
- #789: a refusal's reason is logged with no value, one clean name is one rookie, a stored `new` gives way to an exact match (PR #1036 issuecomment-8120162303).
- #998's page half: the two small tables of the trade page follow the filter (its issuecomment-8120365266).
- The turns on `run_pipeline.py` and `docs/data_model.yml`: #559 PR 2 before #558 brief 5, #1029 at once (#884 issuecomment-8120512475).
- PR #901 carries the link to the review queue, for a football commissioner and an app admin (its issuecomment-8120496695).
- The root README's Checks part names no check and points to `CONTRIBUTING.md`; #1031's PR carries it (#1031 issuecomment-8120512880).
- #999: activity and pieces count the roster's season only, and carry the date of the ledger (its issuecomment-8120591613).
- 2026-12-27, Ben: go for #999, both PRs, the trade tool's profile with it (its issuecomment-8120730645).
- F1 of PR #1036: each apply step first applies again what the target table lost (its issuecomment-8120839388).
- #1045 keeps two of its four points; the others are #484's and #1040's (its body).
- PR #1048: its test also runs in the `checks` job, so the PR changes a gate (its issuecomment-8120866038).
- #868's PR 2: its tier is medium; the tests that guard the Contracts page move, none is lost (its issuecomment-8121005411).
- F1 of PR #1036, rookie names: only the alias says that a write is lost; `03y` is not run any more (#789 issuecomment-8121020370, #392 issuecomment-8121021428).
- 2026-12-27, Ben: merge word for PR #1049, merged as `4b35a5e` (its issuecomment-8121202741); #913 is closed.
- 2026-12-27, Ben: a pick of a year with no price costs what the same round costs in the last priced year (#1050 issuecomment-8121255827).
- 2026-12-27, Ben: a commissioner may veto a trade as an exception, on judgement; bylaws 6.3 and 6.4 stay (#1042 issuecomment-8121274675, issuecomment-8121280512; #864 issuecomment-8121275136).
- PR #1048: no breach (its issuecomment-8121201558); merged as `9fcad55`.
- 2026-12-27, Ben: merge word for PR #1051, with principle 5's sentence on trades; merged as `bea59b5` (#1042 issuecomment-8121749386).
- 2026-12-27, Ben: journey pages for built pages only, five (#1053).
- N1 of PR #1036: a lost `new_player` is worked beside an open row with a live `new_player`, rookie queue only (its issuecomment-8121631547).
- #93 is cut to the dead-man's switch, low and held; `--reclose` is #116's (#918 issuecomment-8121797619).
- #1058 rides in #1050's PR; a dash counts as the worst rank in the small tables too (its issuecomment-8122273510).
- #407 is the talk with Ben now, #548 a record, #393 no longer waits for #392 (#918 issuecomment-8122375608).
- #1044 takes the further stale places inside its five files; its go holds (#918 issuecomment-8122290646).
- #523 is split: #1055 is the crosswalk, due by 2027-06-01; #473 brief 4b is #1056; #788's live test is #1057 (#918 issuecomment-8122091730).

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
