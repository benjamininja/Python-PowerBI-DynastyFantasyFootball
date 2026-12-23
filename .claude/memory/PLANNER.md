# PLANNER — the planner's state

The planner (`.claude/agents/dff-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the daily state
PR's diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

Shape approved by Ben on 2026-11-14 (tools #161 issuecomment-6886175657;
design issuecomment-6886003169). The stacked items this file held until then
are in git: the last commit with them is `53104a9` on the state branch.

## Current

**Saved:** 2026-12-23, after 15:20Z, session 62b3685e-1e4c-4be6-a318-0aba2642a932. Compacted since the last clear: yes, twice, so the next boundary is a clear. A stop at the context limit, with work left in items 0 and 1. Block: 102 lines, 16,636 bytes, against 300 and 18,000. Read list: about 28,000 bytes. `main` stood at `44d87f0`. State branch: `state/dff-planner` (worktree state-planner: enter it with `EnterWorktree` to write, leave it with keep; no open state PR. GitHub deletes the branch when its PR merges, so push it again after each merge). The branch still carries the old role file names; read the role file from `main`.

Standing facts: the planner writes nothing in the main checkout except its own queue entries, and those only after tools #142 merges; until then it sends a ready entry to the manager. A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`. Ticket text written in a scratchpad is checked for personal details by eye.

### Next (in order)

0. **First, before PR #886 merges: rule the personal-assistant's six findings on the start packets** (#884 issuecomment-7997866640, not checked yet). Finding 1 is on PR #886's own text (`RESUME.md` on the general manager's read list); the PR carries a note. Findings 3 and 4 are the manager's file. Answer the assistant in one message: a ticket number or "rejected" per finding.
   **Then finish what the last session stopped in:**
   a. **Restate #867's body** from its last comment (issuecomment-7997771235: Ben's "Build without", the facts, the base branch). Only then may it be dispatched.
   b. **File the reinvestment ticket:** bylaws 11.2 adds a bought tier to the cap, the code subtracts it. Evidence and places: #864 issuecomment-7997771324. No team bought one, so no figure is wrong. Advice: medium, `lane:etl`, milestone Fixes and gaps, a dated note in ADR-0016, `cap-ledger-auditor`.
   c. **File the check that shows the age of each published table** (item 2). Advice: medium, `lane:etl`, a Review check with a limit in days per table in `docs/data_model.yml`, named in the weekly digest; after PRs #888 and #889.
   d. **#879:** its body reads sound; post "text checked", it starts after PRs #888 and #889.
   e. **Tell the manager, in one message, after its clear:** Ben's answers (#884 issuecomment-7997219948, #558 issuecomment-7997771251, #867 issuecomment-7997771235), and what is ready: #279, #788, #413 (after PR #893), #558 brief 4. PR #886 is marked ready.
1. **Lanes (#884).** Ben: "ETL and app (Recommended)" start beside the general manager, which keeps docs (issuecomment-7997219948). ADR-0024 bars a *switch* between 2026-12-03 and 2027-01-07, not a build.
   a. PR #890 (`c0586d5`, the planner's text is in: 435 lines, 31,687 bytes) and PR #886 (`562626b`, ready) are green. PR #886 waits for item 0's ruling; then both wait for Ben's one merge word, in the manager's chat.
   b. When both are on `main`: post a new first Next list for etl and app on #884, then start the two managers, each with its start line from the role file. Ben types `session-dispatch` in each. Add them to Peers.
   c. Restated and checked on 2026-12-23: #279, #788, #633, #413 (issuecomment-7997686812). Left: #663.
   d. **The rollover (#558): Ben's go for briefs 2 to 5.** The re-check with order and rulings is issuecomment-7997687634: 4 now, 5 after PR #888 (merged by 2027-01-31), 2 after PR #889, 3 after #879. A rollover also needs a hand load after March 1 (#557 issuecomment-7997688675). Then check #559 and #553 against `main` and bring them to Ben.
   e. Read every other "after 2027-01-07" and "waits for" line on open tickets for the same error.
2. **Stale data owners see:** rosters and cap are from 2026-11-22 and DraftSharks ranks from 2026-07-31, while the daily run is green. The way out: #879, then the hand load (#429); and #413. The check on each table's age: item 0c.
   **#93:** the dead-man's switch waits until February (issuecomment-7994210618). **#851:** the manager posts the first scheduled run on 3.15 and closes it; if it fails, look at `nflreadpy` 0.2.0 first (issuecomment-7991833338).
3. **Clears and late messages (Ben's request, 2026-12-23):** a peer's message that lands after a session has prepared sets it working again. It is with the Tools planner on tools #351 (issuecomment-7992894441); the clear alarm is tools #400, being built. Until a rule says otherwise, this session leaves a peer's message that comes after its hand-over for after the clear, and says so in one line. **#746:** the go-word trial's count and Ben's button are due by 2027-01-18.
4. **Discord, on Ben's buttons of 2026-12-23:** the bot is in planned downtime; **#875** (owner-led) brings the host to Ben by button in February 2027, before the March 1 rollover. #604, #823 and #878 are merged. **#876** is PR #888: the fix at `3f1c3f7` is read, the breach is closed (PR #888 issuecomment-7996829413); its code review and Ben's word are left. **#524** is PR #889: the must-change is in at `536e5c0`, no breach (issuecomment-7996830403). The manager's re-check then found a new blocking finding, N1 (issuecomment-7996758596), which this read did not see; a new head `3e53049` was pushed after it. Read the ADR's last paragraph at the final head. Ben gets the number beside the merge question: about 28 new Review findings at the next Daily Run. **The order of the PRs that edit `CLAUDE.md`:** #682 (PR #887, open; early build has Ben's go, #682 issuecomment-7994075137), then #633. #637 no longer edits it. The notice to the league was given to Ben in chat to post by hand.
5. **PR #865** (draft, branch `docs/contributors`, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for Ben's merge word at its head. No comment on it at 2026-12-23. After the merge: #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line. The repository listed two collaborators on 2026-12-23; whose the second login is was not read (#673 issuecomment-7439408210).
6. **#429:** Ben renames the two transaction downloads to the loader's pattern and puts them in the raw folder; then the shadow load runs (#761). **The main checkout has no `data/raw/` folder (seen 2026-12-23), and the manager's shadow rebuild for PR #889 stopped on that: find out from Ben where the two downloads are before he gets the steps.** It writes nothing to the store, so it waits on nothing else. **No `--write` before #879** (medium, filed 2026-12-23): a real load would publish at the next Daily Run, or fail the Dead Money Gate, hold `fantrax_core` and be undone (#429 issuecomment-7993304306). #879 has Ben's go. The Fantrax support ticket had no reply at the last check.
7. **#864** (owner-led): the 2027-28 bylaws and money. Nothing to do until Ben takes it up.
8. **dotclaude:** PR #19 merged on Ben's word as `b35e43a`, and `~/.claude` is level with it. Its branch and two local ones, `memory/vscode-open` and `config/settings-dispatch`, stay: a delete needs his word, and the guard hook refused the two local ones.
9. **With the partner:** their record of 2026-12-19 wants one repository and one database for every league (SpunkyLlama/fantasy-baseball-etl#65); Ben's answers on #658 say two of each. Their own ADR on it waits for their basketball load (their #64), which was blocked at 2026-12-20. So nothing presses: put the question to Ben before any baseball or basketball build, with #678.
10. **The coupling of `02j` (nflverse) to `04p` (fantrax_core)** is undecided (#848 issuecomment-7913128590). Raise it by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core.

**Items 11, 12, 14, 16 and 17 were last checked against the record on 2026-11-29 or 2026-12-05, except where a line says otherwise. Read each again before acting.**

11. **The review queue builds** (#412 issuecomment-7256115656): #788 now, on PR #887's branch (restated 2026-12-23, Ben's go), then #789 (its PR merges with #788's page, not before), then #790, whose PR the planner reads (a workflow file). #789 is restated (issuecomment-7260840634). **#826** (medium): two migration PRs can merge in the order that breaks the push; the planner reads its PR.
12. **#473 brief 4:** the fix goes in `04p` (issuecomment-7256425844). First the manager posts the capture lines for DL, LB and DB; any that pays above 0 parks. The comparison of captures must be re-scoped, since the raw files were lost with the old PC; b473-history's pushed commits are in draft PR #827. After the run: the planner's read, then the figures to Ben, laid out in chat, on whether the bar tightens (issuecomment-7243906914). **#522 and #523** need `Profile:` and `venv:` lines as lines of their own before a dispatch; both wait on brief 4, and #523 also on #521 (still open 2026-12-23; #554 is closed). The Close check's 0.01 against #522's threshold is Ben's, before #522's switch (#522 issuecomment-7256287413).
13. **The hand load:** the seed held 0 two-team names (#819 issuecomment-7260501023), so no store for a per-row answer is needed now. #781 (backlog) after #749. The leave-shadow decision for Ben comes once #879 has merged and the ledger's gone 13 are 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor reading first.
14. **The app chain** (GM Desk, design at #791 issuecomment-7917403864): #682 is first: its PR #887 is green at `2f7faa9`, not read by the planner (the manager has not asked), and its merge waits for 2027-01-07. Its smoke test needs the 2027 deadlines in `ops.choice_deadline`. #788 and #867 are built on its branch and merge after it; then #868; #869 after March 1; also #676, #663, #664, #665. Check each body against `main` before its dispatch. #663 and #664 each name their new action in `ROLE_OWN_ACTIONS` (#806). At #665: its body again, its plan's question 4, its PR, then the required-check question to Ben. The after-deadline copy brief has no ticket (#548 issuecomment-7104493151): file it when it is next.
15. **Waiting on Ben's go, through the manager:** #857, #683, #687, #590; the header lines of the last four were put in form on 2026-12-23. #655 and #853 are done; their close is the manager's. **#877** (medium, backlog): `nflreadpy` 0.2 drops four team abbreviations by default.
16. **Not ready for Ben yet:** the waiting-approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory, never the first, which is full (#564 issuecomment-7260528321).
17. **Parked or held:** the cut of 2026-11-27 (#746 issuecomment-7219555230): #620, #749, #746; #592; Power BI (#563, #567, #624, #556, #211, #399, #511, #512); #462 and #463 (before 2027-05-01); #491 until #454's B5 merges; **#814** until tools #366 merges: then restate it and name its five Featured again. Until then no dynasty session writes a board.

**No ticket yet, noted so they are not lost:** the other steps that match a team by name (#770's plan); per-league settings (#658); what a stored `owner` role gives; the generator tying every named successor into a held file (PR #734 issuecomment-7217217148); dynasty's stage-builder file against tools PR #270; the consultant line in `GOAL-RUN.md`.

**At filing, always:** a new ticket gets a milestone, and one filed from a map is linked as that map's sub-issue (#814 issuecomment-7259063888).

### Lane board

Read 2026-12-23, by label. Bring it to Ben at each check-in.

| Lane | In flight | Next | Held or waiting, and why |
|---|---|---|---|
| etl | #876 (PR #888) and #524 (PR #889), each with a blocking review finding; #589 (PR #893) and #568 (PR #894), Green, wait for Ben's word | #558 brief 4, #413 (after PR #893), #879 (after PRs #888 and #889), #558 briefs 5, 2, 3; then #857, #826, #590, #683, #559, #553 | #473 to #478, #521 to #523 (baseline order); #789, #790 (after #788); #392 to #395 (after #391); #462 to #464, #491 (held) |
| app | #682 (PR #887, review due) | #279, #788, #867 (body first: item 0a), #663 | #868 (after #867), #664, #665; #869 (after March 1); #485 (after #413); #398 (the #407 grill with Ben); Power BI (backlog); #875 (February) |
| docs | #637 (PR #891, waits for Ben's word) | #633 (restated; after PR #887) | #864 (Ben takes it up); #151 (map) |
| general | none | none | #851 (first scheduled run); #814 (tools #366); #620, #746, #681 (backlog); #673 (the partner); #564, #452, #237, #162 (standing) |

### Waiting

**On Ben.** No queue entry from this session. In the manager's chat: the merge words, PR #891 first, then the lane PRs, #893 and #894. In the planner's chat: nothing. By hand: the league notice (item 4), PR #865 to SpunkyLlama, the two downloads (#429). The old branch `state/dff-central-planner` stays until his word.

**On others.** dff-builder-manager: the two blocking findings on PRs #888 and #889 (issuecomment-7997094935, issuecomment-7997120176). It has handed over for its own clear at `3d118cd`, so nothing was sent to it: item 0e. The tools text PR #401 and builds #142 and #351. No background task runs.

### Peers

Find each by name; send to the `local_...` id. The queue file had no entry on 2026-12-23.

- dff-builder-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025 (Claude session fcb0c650 on 2026-12-23, before its next clear).
- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03.
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (queue id 3db15678-f6e3-4afb-bd1a-ea68774185c5, new after its clear on 2026-12-23).
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a.
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a.

### Reads and checks due

| When | What |
|---|---|
| When tools #401's PR merges | Dynasty's lane text moves onto the shared text (#884). |
| At PR #889's final head | The ADR's last paragraph, and what N1's fix changed. |
| When the manager or the Tools manager asks | The PRs of #790 and #826; tools #351's build, tools #187's workflow PR. |
| When tools PR #372 merges | Read at `0ff94d6`, no breach (tools PR #372 issuecomment-7993687967). Ben types `/owner role planner` in this chat, and again after each clear until tools #351. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| After 2027-01-07 | GM Desk pages in order. |
| February 2027 | #875: the bot's host, by button. |
| Before 2027-03-01 | Every rollover ticket on map #557 is live. |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| With Ben, no date | The #561 grill (the 2027-28 ledger's new events); the #407 grill (point-in-time injury). |

### Decided since the last merged state PR

PR #852 merged 2026-12-23 as `e81a5a0`; the list was emptied then.

- 2026-12-23: the dead-man's switch waits until February (#93 issuecomment-7994210618).
- 2026-12-23: four lanes, and an ETL, an app and a docs manager beside the builder manager (#884 issuecomment-7994882600).
- 2026-12-23: ten finished tickets closed: #136, #138, #333, #339, #344, #459, #474, #639, #643, #686 (#884 issuecomment-7995112003).
- 2026-12-23: #589 goes from medium to low, with a brief that finishes PR #595 (#589 issuecomment-7995587990); #637 restated without `CLAUDE.md`; #408 goes on its own (issuecomment-7995588068). The planner's.
- 2026-12-23: on #876, the run before is the last `daily` run; on #524, nflverse's count stands for a player Fantrax had dropped, 0 of them rostered (PR #888 issuecomment-7995861427, PR #889 issuecomment-7995862624). The planner's.
- 2026-12-23: the nine findings on the lane text are ruled: a rules or ADR ticket carries `lane:general`, any lane's PR may correct the README of a folder it changes, the planner starts a manager's session (PR #890 issuecomment-7996828684). The planner's.
- 2026-12-23: the reference notes move to `docs/reference/` (#633 issuecomment-7996499921); the trade card shows next season's room (#279 issuecomment-7996500741); #359 and #545 closed.
- 2026-12-23: ETL and app managers start first, and one go for #879, #413, #867 and #788 (#884 issuecomment-7997219948); one go for #558 briefs 2 to 5 (issuecomment-7997771251); the team page without deferrals (#867); no tier was bought (#864). Ben's.
- 2026-12-23: on #558, a season hold does not fail the run, and a hand load refuses to write during it (issuecomment-7997687634). The planner's.

## Reference

### What the planner answers for (owner, 2026-10-12)

The maps and their tickets, tiers, milestones and the Project; the role files' text; README, CONTRIBUTING and the repository's public face. The owner-queue mod is the Tools planner's since 2026-11-24 (Ben's button; tools #137 issuecomment-7132677793), replacing the lane ruling of 2026-11-09. Where the maps and `GOAL-RUN.md`'s stage table disagree, the maps win and the planner tells the manager.

### Maps

| Map | What | Status, 2026-11-14 |
|---|---|---|
| #69 | Supabase storage foundation (Stage C) | Cutover complete 2026-11-08; open tickets remain |
| #70 | In-season Fantrax flows (Stage D) | #130 closed; #93 keeps brief 5; #116, #412, #551 open |
| #66, #71 | Waiver signal; nflverse stats | Closed 2026-10-12 |
| #151 | Metadata and principles | Tickets closed; fog items unticketed |
| #162 | Session roles and plugin | Open |
| #375 | ETL flow, cadence, domains | The live working map (milestone 6) |
| #557 | Season rollover 2027 | #548, #554, #558, #559, #553, #566; grills #560, #561 |

### Milestones, Project, labels

Milestones: 1 Stage A: Ledger and cap; 2 Stage B: Seam; 3 Stage C: Postgres; 4 Stage D: Schedule; 5 Tooling and upkeep; 6 Domains and step registry. Project 2, "Dynasty FF: plan", adds tickets by itself and has no field of its own. Labels: `tier:low`, `tier:medium`, `tier:high`, `owner-led`, `backlog`, and the `wayfinder:*` set.

### Standing rulings stated to the planner (owner; the rule sources hold the rest)

- **State PRs:** one a day (2026-10-31), a fresh branch per batch (2026-11-14). Claude merges on Ben's word, head-pinned, with every check passing.
- **Never carry a prose Waiting-on-Ben list** (2026-11-14): each item is a queue entry or a pop-up as soon as it is ready, with the context to agree. An item blocked by something else says what blocks it.
- **A parked question stays parked** until Ben raises it.
- **A relayed button answer** is recorded on its ticket with the question, the exact words and the time.
- **A queue entry never carries an `Answer:` line**; a pane Note is never approval.
- **Closing a ticket is the manager's**; the two-key merge and the scoping session for a high ticket are in the rule sources.
- **Sources:** Reddit is human-only; KeepTradeCut, FantasyPros and PFF are rejected; `robots.txt` is read first; no amounts in public records; a takedown is answered in 72 hours; `fxpa` keeps running for 30 days from the letter's sending.

### Conventions

- The state worktree is the one on the current `docs/state-*` branch (`git worktree list`). Before reading and before every push: `git pull --rebase origin <branch>`. Commit with an explicit `git add` of this file; push with `git push origin HEAD:<branch>`; never force.
- A planner PR's worktree may need a `.venv` junction for the commit hooks; remove the junction before the worktree. A merged PR's local branch whose tip is behind the merged head (a second session pushed to it) is refused a delete by the hook. Leave it until tools #215's hook change lands; the closeout line is the Tools planner's to word (its advice: an object-only fetch of the PR's head, then the delete). In a planner PR's worktree, pull the branch before the merge whenever another session has pushed to it.
- Supabase is looked at only through the `supabase-dynasty` connector, read-only.
- To search for text that looks like a git command, use the search tool, not a shell grep: the git guardrail hook reads the pattern as the command.
- Push as a plain command of its own that names the branch, never a bare push inside a chained command: the guardrail hook then reads the main checkout's branch and refuses. The same hook refuses any shell command whose text holds a push line, so such text is written with the Edit or Write tool.
- Before ruling on an order of tickets, trace every blocker end to end. Before calling a ticket unblocked, read its acceptance, its merged PRs and its comments. A change asked for on a PR is checked on `main` after the merge. A rule is never cited for more than its text says.
- Before queuing a Decision for Ben, check whether an ADR already gives it to the planner, and rule what has no owner-visible stake. A question to Ben says first what an owner would see change (2026-11-23: the `locked_value` question cost him two rounds). On a safety or design question, make the broad second pass (likelihood by impact, best practice, the vendor's own guidance) before the first recommendation.
- Before removing a worktree: list junctions and links inside it and remove the link, never its target; then remove and confirm (#655). A planner PR's worktree uses a throwaway venv with a `.pth` file, never a junction.
- Time stamps come from `date -u`. Check the GitHub rate limit before a burst of calls; every session shares it.
- An issue body is edited as bytes, LF only, through a body file. A page drawn by JavaScript is read in the built-in browser. An Action for a GitHub login refresh says to run it in a real terminal.
- **Advisory detail never goes on a public ticket, a state file or a commit message** while the advisory is a draft: an unfixed gap, the command forms that use it, a trial of it. The detail goes into the draft advisory; the public record is a pointer. Before posting anything from #564's security side, ask: does this name something no rule refuses today?
- A Bash permission rule that ends in `:*` reads the colon as part of the wildcard, not as a colon (the Claude Code permission docs).
- Every push to the state branch queues a full set of checks twice (once for the push, once for the PR), and `storage-pg` takes 12 to 15 minutes. Three quick state pushes on 2026-11-15 backed the queue up for every open PR. Collect state edits and push once per seam.
- A message queued to a peer shortly before its clear can be lost. After a peer says it has cleared, check the record (the queue file, the ticket) for anything sent to its old session and send it again.
- No reset prompt file is kept (the owner, 2026-11-28; session-rules 0.7.0, step 5 of the prep): a prep pushes this file, then gives the owner what he types, each in its own code block.
- The draft advisory's text is limited to 65,535 characters (62,515 on 2026-11-15) and both planners write to it. Read it again right before every save, check that the other planner's text is unchanged byte for byte, and keep a new section short.
- A check command written for Ben is run against the real files before it is sent. In PowerShell, a `$( )` inside a double-quoted string does not parse when a quoted value in it holds an unbalanced parenthesis: compute such a value into a variable first.
- In Git Bash, set `MSYS_NO_PATHCONV=1` before a `git show <ref>:<path>`, or the argument is rewritten into a Windows path.
- Dates: trade deadline 2026-11-16; re-sign deadline 2026-11-19, 23:59:59 Eastern; Close Days are Fridays; 2027-28 starts Mar 1.

### Lessons kept

- Text handed to Ben to paste into a document is checked against that document's current numbering and wording first.
- A PR read checks each rule of the ticket against the owner's decision it serves, not only against the rule's own wording (PR #824's F1).
- A relayed answer is acted on only after its quote is found in the sender's transcript, or Ben is asked again by button.
- A subagent's tally is checked row by row where a class is soft (tools #376).
- Before refreshing a brief, read the owner's answers on its ticket again; read a topic's tickets before writing that something has no ticket.
- In a grill, Ben reads a whole round laid out in chat and answers by question number; one or two single decisions go by button, laid out above the pop-up.
- A command Ben must run goes in the option's own text and again in the closing message, never only above a pop-up.
- A peer missing from `ListAgents` is not gone: read the app's session list and send to its `local_...` id.
- The Write tool saves CRLF here: strip it before a body file goes to GitHub. Git Bash eats the backslashes of an inline jq filter: use a file and `jq -f`.
- A PR's head can move after a read: look again before the turn ends.
- The git guard refuses a forced delete of a branch whose tip is no merged PR's head, and any shell command that only names that delete.

### The start line

It stands in the role file (`.claude/agents/dff-planner.md`, since PR #795) and names the branch `state/dff-planner`. No resume prompt is kept here. After a clear: send the manager and the Tools planner the new session id (the manager re-keys the planner's queue entries). Advisory detail goes on no public ticket, state file or commit message.
