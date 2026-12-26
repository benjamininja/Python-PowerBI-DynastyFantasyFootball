# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the state PR's
diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

## Current

**Saved:** 2026-12-26, 17:15Z, session 3e9e2536-4a1f-4a08-8fd1-bf2d20a5c1b8, at work, **not prepared**. Not compacted since its clear of 17:04Z. State branch: `state/dff-planner` (worktree state-planner; write with `git -C`; GitHub deletes the branch when its PR merges: push it again). The open PRs, the issue list, the `waits:planner` list, the queue and the three managers' chats were read at 17:05Z; the lane board's waiting column was not re-read ticket by ticket. No background command runs.

### Next (in order)

**Resets:** none is due (17:05Z). All three managers were cleared on 2026-12-26 and work. Look at the chat (`list_events`), not at Saved alone.

1. **First, in this order:**
   0. **PR #1020** (#633 part 2, PR A, head `2038fe3`, branch `docs/notes-to-reference`, worktree p633-notes): the document review is over, nothing blocking, and three of its four advisories are taken (its issuecomment-8098560209; the fourth is dff-docs-manager's, in `GOAL-RUN.md`). It merges after PR #1016, whose turn on `docs/data_model.yml` comes first (dff-etl-manager puts a line on PR #1020): take `main` in, then Ben's word by button at the new head, in this chat. Then the line in the root memory index that names the old folder (root `MEMORY.md`, line 28) gets its own small dotclaude PR.
   a. **PR #1023** (PR B, head `9931531`, branch `docs/rule-texts`, worktree p633-rules): reviewed, nothing blocking, CI green at that head. It merges right after PR #1020, on Ben's word; one question may name both. **With that question** goes the line that `.claude/managers.settings.json:6` needs, Ben's own file (the planner's comment on PR #1023). #976 closes with it. F12 needs no builder (#633 issuecomment-8098391884).
   b. **ADR-0008,** a PR of its own once PR #1016 (#962) is merged: the line in the words of PR #1016 issuecomment-8098134893. The fix of F1 (`934c472`) agrees with it, read in the code; add that the step also fails when the source shows no deadline at all, or none for a window whose choices are published. The same comment rules F2: `dim_choice_window` leaves the shrink Gate only if the step itself fails on a lost deadline; once the fix is in, that goes into #559's PR 2 brief, and Ben's merge question names it; #394's Chain `future_picks` gets its line after its PR 2.
   c. **#1006:** Ben's login step and first count are in his queue; the Daily Run of 2026-12-26 is done, so he can start. On his counts: post them on #1006, give the team ids with him, then the store step waits for 4i. **#394's first start** is in the queue (PR 1 is merged, `4b6c848`). Any `[error]` line of that run comes to this planner.
   d. **#1004** (medium, after #963) has no go: ask once #963 is near.
   e. **With Ben, the #561 grill** (the 2027-28 ledger's new events): it is ripe by his own date, and #566 (before 2027-03-01) and #393 wait for it. **The list of eight questions, with facts and advice, is #561 issuecomment-8098648198.** Ask them in that order, one at a time, by button.
2. **The overview page** is #999 (high, two PRs, no go). **Next:** its two briefs, once #868's PR 1b-2 is merged; the drawing is Ben's private canvas "GM Desk overview page mock-up". #998 goes first: its backend half is merged (PR #1011; its issuecomment-8095950033 fixes names that #999 uses too); the page half's brief is owed when #868's 1c is near its merge. #868's 1b-1 is merged (PR #1014, `f61ae4c`).
3. **Nothing else is open in the grill of #960:** the third season waits for #560, and the three leagues follow ADR-0026 decision 8.
4. **The planner's own work, in order:**
   a. **#663's design pass is done** (its issuecomment-8098447924): #663 is the database half (`lane:etl`, medium), #1024 the page half (`lane:app`, medium). Both are held for Ben's go, asked once the etl lane's work for 2027-03-01 is on `main`; the planner's ADR-0026 amendment comes with it. **#664 is split too** (its issuecomment-8098611223): #664 is the database half (`lane:etl`, medium), #1025 the page half (`lane:app`, medium). Both are held for the same go as #663; the same ADR-0026 amendment names `shared.team_access_facts()` (its text is in #664's body).
   b. **The other splits,** by Ben's lane rules (#884 issuecomment-8005577923): #523 near its turn, and #473 briefs 11 to 13 after brief 7's rows exist (#677 is held for a second league).
   c. **#473:** brief 4 is two PRs now, 4a and 4b (its issuecomment-8097786273), with Ben's go (issuecomment-8097917533). On 4b's figures: whether the bar tightens goes to Ben (issuecomment-7243906914), and a solo-tackle map line may come to the planner. Then #522's body is read again, then #523, live before the 2027 rookies can be rostered (its issuecomment-8037794818).
   d. **#93** keeps only its brief 4 (February) and `--reclose`, which goes with the Drift sweep of #116.
   e. **The shared standard** is in force (tools `docs/work-standard.md`, tools #487). Dynasty's ten milestones are set and read back; the way back is #918 issuecomment-8095345556. The labels are done (#884 issuecomment-8096031844; the two old ones are deleted). Left is the board, which waits for tools #366. No `held` comes off a ticket that waits for another one or for its turn on a file until the dispatch rules read those. Claims: an assignee is always a person; sessions assign nobody.
   f. **#429, the first hand load,** goes through #1006, on Ben's PC. Two fresh downloads of 2026-12-26 are in Ben's folder; three team names need his team id. #551's switch stands on the load. F4 of #879 (should a load survive a held Chain) goes to Ben with the decision of i.
   g. **#633 part 2** is item 1 now (PR A and PR B open). #895 follows PR B. The text for `GOAL-RUN.md` is on #633 issuecomment-8098202454. `GOAL-RUN.md`'s copies of the shared `references/lanes.md` can go too, but for the two points of tools PR #480 issuecomment-8094400878 (merged); its text is dff-docs-manager's, so it is proposed on a ticket.
   h. **#790,** once #789 is in: his go again (#789 issuecomment-8035215140), and the page's sentence on when a decision applies (#913 issuecomment-8035733607).
   i. **After #879:** the leave-shadow decision for Ben, once a new shadow load shows the ledger's gone 13 at 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor first; F4 of PR #928 goes with it (advice: no).
   j. **PR #865** (draft, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for the merge word at its head. #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line.
   k. **One view for Ben** of what is in work and held (#918), then persona and journey pages (#913 issuecomment-8039394141).
   l. **`02j` (nflverse) in `04p`'s Chain** (#848 issuecomment-7913128590): by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core.
5. **Not ready for Ben:** the approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory; the first is full (#564 issuecomment-7260528321).

### Lane board

Three lanes, no fallback (Ben, 2026-12-26). Read ticket by ticket on 2026-12-24, 21:00Z; the changes since are in, to 2026-12-26, 16:35Z. The order and its reasons: #884 issuecomment-8046088876, with the additions of issuecomment-8070080540, issuecomment-8092449588 and issuecomment-8093189240.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | #394 (PR 1 is merged, `4b6c848`; Ben's first start is in his queue); #953 and #559's publish (Ben's three starts, in his queue); #1006 (merged, `6c6a7dc`; open until Ben's first count); #962 (PR #1016, F1 is closed, its issuecomment-8098458430; it waits for `storage-pg`, then Ben's merge word in dff-etl-manager's chat; by 2027-01-20); #988 (merged; open until a daily run publishes `nflverse`) | #1012 (low; PR #1022 is open), **#473 brief 4a** (low, go given; with or after #1012); #559 PR 2 after #962 (PR 1 is merged, `20f4792`); #558 brief 3; #980 (in its turn on `docs/data_model.yml`); #954 after #953; #521 (Ben's go of 2026-11-12; he runs the migrate workflow), with #967 riding | On `run_pipeline.py`, one at a time after #962: #789 (go given; with PR #901), #558 brief 5, #394 PR 2 (daily, go given), #551 briefs 2 to 5 (7 in any free migration turn; go given at its turn: also after #559; its issuecomment-8097036284), #683 with #978, #719 with #720 (Ben's go), #981 (go given), then #996 (what PR #993 leaves in the runner; no go yet; the six advisories of PR #993 ride there). #559 (go given; after #962), then #963 (go given; after #559 and #558 brief 4). #484, with #997 riding (low). #790 (4h). #391 after that chain, then #392, #393 and #906 (held until #392). #473 brief 4b (medium, go given; after 4a's first Daily Run, #962, #559 PR 2 and #980; by 2027-02-15), then #522, then #523. #93 (February). #553 (go given 2026-12-26; after #559; before 2027-03-01), #1004 (after #963; no go), #566 (before 2027-03-01). #663, then #664 (after the work for 2027-03-01; no go yet). #592 (after #962; before 2027-03-01, since it now takes the season's last day too; no go yet). #965 (once #964 is live). #403 (July). Held: #111 (after #523 and #789), #462 (Ben's sites), #464 (27 of 30 sources to re-cite), #478 (#473 brief 7). No order yet: #116, #407, #430, #454 (the planner's C1 brief), #463, #475, #476, #491, #676 |
| app | #868's brief 1b-2 is next | #998's backend half is merged (`7880c5a`). #868: after 1b-2, 1c and 2 (issuecomment-8093024527; to 1c by 2027-01-24; 2 waits for Ben's look at the live page), then #998's page half, then #964 (go given; after #559 PR 2; live by 2027-02-15). PR #901 (#788) with #789, after a new security read. #999 (2; after #998, gives way to #964). #966 (after #965). #1024 (after #663), then #1025 (after #664), then #665. #682, and its parent #548 (a save needs an open window: the re-sign window of 2027-28, #913 issuecomment-8042820447). #869 (the folder move, after March 1). #398 (the #407 grill). #875 (February), and after it the look at #485's boards in Discord (PR #982 is merged, `2a9ad56`). #477 (held) |
| docs | #633 part 2 (the planner's PR #1020, then PR #1023) | #895 after it | #864 (Ben takes it up). #814 (held on tools #366: restate it and name its five Featured again; until then no dynasty session writes a board). #673 (4j). #746. #976 (4g). Standing: #237, #564, #884, #913, #918 |

Parked: 10 tickets, `held` since 2026-12-26, each with what takes it up and what closes it unbuilt (#918 issuecomment-8093349565). #624 is the one Power BI ticket. The maps #151 and #162 have no open child; closing a map is Ben's.

### Waiting

**On Ben, in the queue:** dff-etl-manager's actions "Start the pick owners step from the GitHub button" (#394) and "Start the three owner steps from the GitHub button" (#953, #559); this planner's action "Give the PC its database login back, then run the first count of the monthly load" (#1006), `Session: 3e9e2536-4a1f-4a08-8fd1-bf2d20a5c1b8`.

**On Ben, by hand:** the league notice about the bot's downtime; PR #865 to SpunkyLlama (4j); the store's team-name list, before the shadow load (#429 issuecomment-8046100429).

**On others.** The merge of PR #1016, Green at `934c472`, on Ben's word in dff-etl-manager's chat. The Tools planner takes this planner's three answers (tools #212 issuecomment-8094400203, #486 issuecomment-8094400570, PR #480 issuecomment-8094400878) to Ben.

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
| 2027-02-01 | Will #964, the page's locked decisions and next season, be live by 2027-02-15? If not, the question of a file for the 2027 rollover goes back to Ben. |
| February 2027 | #875, the bot's host, by button; #93's dead-man's switch. |
| 2027-01-20, 2027-01-31 | Is #962, then #559, on `main`? The page waits for both. |
| 2027-02-15 | Has one load gone through by #1006's command? The rollover needs one on or after 2027-03-01. |
| Before 2027-03-01 | #558, #963, #968 and #553 are live. From that day a rollover needs the hand load (#557 issuecomment-7997688675). |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| August 2027 | #941: build it, or close it unbuilt. |
| Once the 2027-28 trade deadline is set | #749. The two dates of the first re-sign window, from Ben by button; then the command of `scripts/print_choice_deadline.py`, in full. |
| Before any baseball build | The #678 grill. |
| With Ben, no date | The #407 grill (point-in-time injury); #864 (bylaws and money). |

### Decided since the last merged state PR

- #633 part 2 is two PRs: the notes move, then the rule and public texts (Ben, #633 issuecomment-8098093118).
- The three advisories on 04u go into #394's brief 2 (PR #1018 issuecomment-8098043466).
- #663 is split in two, and its seven faults are mended (#663 issuecomment-8098447924).
- #664 is split in two; the count of choice rows stays as ADR-0026 decision 3 has it (#664 issuecomment-8098611223).
- `dim_choice_window` and the shrink Gate; new words for the ADR-0008 line of #962 (PR #1016 issuecomment-8098134893).

## Reference

**Maps.** #69 storage: only #111 is open. #70 in-season flows: #93 and #116 are open. #375 ETL flow and domains: the live working map. #557 rollover 2027: #553, #558 to #561, #566, #1004. #151 and #162: every child is closed. #680 baseball's first pages: backlog. Closed: #66, #71.

**Milestones** (what each covers and when it is done stand in its description). 4 The data refreshes itself and says when it is wrong, 5 Upkeep, 6 One list of steps, named by domain, 7 Owners and the commissioner act in GM Desk, 8 An owner sees team, contracts and cap in one place, 9 Season 2027-28 opens right (due 2027-03-01), 10 Three leagues, one sign-in, 11 Every source may be used, and is checked, 12 Our own projections beat a simple guess, 13 Off the Fantrax pages. Each open ticket has exactly one, set at filing with tier and lane.

**Labels.** `tier:low`, `tier:medium`, `tier:high`, `tier:none`; `lane:etl`, `lane:app`, `lane:docs` (`lane:general` and `backlog` were deleted 2026-12-26); `held`, `owner-led`, `waits:planner` (made 2026-12-26), `wayfinder:*` (only on a map and the tickets under it). No `tier:haiku` label exists.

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
