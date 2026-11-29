# PLANNER — the planner's state

The planner (`.claude/agents/dff-central-planner.md`) writes this file and no
other in `.claude/memory/`. It has two blocks. **Current** is rewritten at
every save and holds what a new planner session needs to act. **Reference**
changes slowly. Nothing is stacked: history is in git, and the daily state
PR's diff shows what moved and what was decided. The rules are in the
`session-rules` skill, `GOAL-RUN.md` and the role file; this file is state.

Shape approved by Ben on 2026-11-14 (tools #161 issuecomment-6886175657;
design issuecomment-6886003169). The stacked items this file held until then
are in git: the last commit with them is `53104a9` on the state branch.

## Current

**Saved:** 2026-11-29 14:35Z by the machine's clock (`date -u`; this day's earlier saves guessed the hour and ran up to 90 minutes fast), session 8387f534-64b1-46c0-9b0c-9ea43fce74e5, PREPARED FOR A BOUNDARY at Ben's ask (he asked for a compact again; a clear is due by rule and he was told so again). No question of the planner's is open with Ben. **The manager's report of 14:30Z:** #801 is dispatched on Ben's go as b801-myroles (medium, `venv: light`, base `7003d2a`; #801 issuecomment-7257336434); all three #786 queue entries are gone, the address and key Action included (Ben marked it done), and the three answers are relayed to b786-signin, which stays parked until #801 merges; #803 waits for #786's merge and Ben's go; the old state branch and worktree come out after this session's clear. **The manager has the planner's report** (sent 14:24Z; the manager's process was not listed from about 14:00Z to 14:22Z, though its app session, `local_102f2ba0-b400-4be8-a986-c12c63f83f34`, was there the whole time: see the lesson below): Ben's two answers on #786 (item 7), so both of its #786 Decision entries can leave; #801 may dispatch at Ben's go; #803 dispatches after #786 merges, at Ben's go; b786-signin stays parked until #801 merges and the address and key Action is answered; the old state branch is free to remove after this session's clear. Compacts since the last clear: 3. **The next boundary is a clear** (three compacts are reached; and the closeout pull notices of 2026-11-29: the `owner-queue` mod, tools PR #326; `session-dispatch`, tools PR #338; `session-rules`, tools PR #341, merged `ee2e22c`; and the git-guardrails hook, tools PR #211, merged `e9270b6`, per the Tools manager's notice, which also meets half of item 8's wait for the draft advisory's new day). No background task is running. **State branch: `state/dff-central-planner` only** (worktree state-planner, made from `main` 2026-11-29). PR #795 merged as `522309b` on Ben's word (the manager merged it), so the start line in the role file names this branch; the planner commits nothing more on `docs/state-2026-11-22`, which the manager removes with its worktree at a closeout. The manager's `GOAL-RUN.md` PR #798 is merged (`Closes #794`). **No planner PR is open.** Merged by the planner on Ben's word in its chat (2026-11-29, "Merge both"), each at its head with checks passing: #799 as `e268aa3` (two stale pointers to the preferences file, `CLAUDE.md` and `run.ps1`) and #802 as `7003d2a` (ADR-0026 names `app.my_roles` and `shared.caller_roles()`). Planner worktrees: state-planner only; planner-start-lines, planner-pointers and planner-adr0026-roles are removed with their local branches. The session's working folder is still the old shared worktree `state` until its clear. PR #797 (for #793) merged as `46fa9a1`. No scheduled run has happened since PR #782 merged (#520's counts wait for it). A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`. planner-review-queue is removed (the manager's report). Dispatched on Ben's go, per the manager: #793 (b793-reviewregistry, going on after Ben's two answers) and #786 (b786-signin, parked). #721 is closed. This block holds open items only.

### Next (in order)

1. **The review queue (grill #412, done and confirmed by Ben 2026-11-29; record #412 issuecomment-7256115656).** Planner PR #792 merged on Ben's word as `75c8fad`, both readings standing; #412 is closed. Builds, all medium: #793 the registry move (filed 2026-11-29, medium, a new builder; Ben's answer to #784's park: the four `ops.review_*` entries move from `other_tables` into `tables`, the live tables unchanged, the seam learns `jsonb`; merges on Ben's word with the supabase-auditor), then #784 tables (b784-reviewtables, parked until #793 merges; venv light and the touched tests only; the ruling is #784 issuecomment-7256352562), #785 digest, #786 sign-in split from #682, #787 read and decision write, #788 page, #789 apply steps, #790 scheduled check. **For later briefs:** `venv: full` cannot dispatch until Ben adds a full setup list to the dispatch config (the manager's report, 2026-11-29). **#786's Owner Actions are on it** (#786 issuecomment-7256323250) and Ben chose the exact address `app.html` beside `index.html` (#786 issuecomment-7256420601): **#786 is ready for dispatch.** **Owed:** the read of #787's plan when it parks; the read of #790's PR (a workflow file); order #785 against #137 if its find-out says so; restate #682's body after #786 merges. #791 is the owner-led grill on the app's direction (league management): hold it with Ben when he asks.
2. **#473 brief 4: Ben chose the fix in `04p`** (a rule row only where the category's group covers the position's side of the ball); the round for b473-history is posted (#473 issuecomment-7256425844). Its first step is the manager's: post the capture lines for DL, LB and DB under the Offense-group categories; any that pays more than 0 parks. Then the build in `04p` and `02i`, the manager's one run, and the figures here. **Owed after the run:** the planner's read; the new figures to Ben, laid out in chat: whether the bar (1 point plus 5 percent, 90 percent, 2 percent; #473 issuecomment-7243906914) tightens. The PR changes a published table and merges on Ben's word after the planner's read. Before #522 dispatches: its brief says a team figure stands as stored and a per-player figure is never a sum over teams.
3. **The start line and a fixed state branch per role (#711; Ben's answer #711 issuecomment-7256437360).** Planner PR #795 (the two role files; branch `docs/role-start-lines`, worktree planner-start-lines; `Closes #711`) merges on Ben's word, asked by the manager, together with the manager's `GOAL-RUN.md` change (#794, text proposed there). **The move, once (on #794):** the last shared batch on `docs/state-2026-11-22` merges (state PR #796, opened 2026-11-29); then PR #795 and the manager's (#798, merged); the planner made `state/dff-central-planner` from `main` with a worktree of its own (state-planner) and pushed it, 2026-11-29. PR #795 merged as `522309b`. **Done; nothing is left of this item.**
4. **#520 `--live`:** the ticket is `Tier: low` with its brief (#520 issuecomment-7255580495); the manager is told. PR #782 was read at `f1bb63e`, no breach (PR #782 issuecomment-7256287067), and **is merged** (seen 2026-11-29). #520 closes when the first scheduled run after it has written a period from the new step and the manager has posted its counts; the planner reads those counts. Found in the read and put on #522 (issuecomment-7256287413): period 11 on stays `closing` until per-player points are back, and the Close check's 0.01 against #522's threshold is a decision for Ben before #522's live switch. Target before 2026-12-03; if it slips, ask Ben by button about switching in the playoffs.
5. **The hand load:** #779 (low; PR #777's F1 to F4 and PR #772's F7), #780 (medium; PR #772's F2 and F3, count first), #781 (low, backlog, after #749). After #780: frame the leave-shadow decision for Ben once the ledger's gone 13 are 0 or explained (#770 issuecomment-7243792330), with the cap-ledger-auditor reading the ledger side before any real write.
6. **#721 is checked: nothing is left** (#721 issuecomment-7256286748); closing is the manager's.
7. **Dated:** the `02d` switch question is **answered 2026-11-29: A, nflverse after Fantrax's last list** (#524 issuecomment-7256714121; counts in issuecomment-7256590347). #524 is restated as the brief (medium, Profile none, `venv: light`, cap-ledger-auditor at re-proof) and waits for Ben's go to the manager. Still open and the planner's to frame with the leave-shadow question after #780: whether the hand load's first real write may happen during the playoffs. **#786 is parked** on the manager's queue entries (#786 issuecomment-7256629070); Ben took the two Decisions in the planner's chat by pop-up, 2026-11-29 (record: #786 issuecomment-7257127675). **Roles read: answered, the schema ticket first.** Done on it: #801 filed (medium, Profile none, `venv: light`, supabase-auditor); planner PR #802 merged as `7003d2a`, so ADR-0026 decision 10 point 1 names the two objects; notes on #663, #787, #788. **#801 may dispatch at Ben's go** (the manager is told). **Owed:** the read of #801's PR when the manager asks. **Browser run: answered, route 3, the job next** (#786 issuecomment-7257243940; Ben asked for the long-term view first, and the evidence is in issuecomment-7257127675). #786's own PR carries the browser test, skipped on GitHub, run once by the manager at re-proof. **#803 is filed** (medium, Profile none, `venv: light`; a path-filtered workflow of its own, one browser, no stack, not a required check; after #786 merges, at Ben's go; merges on Ben's word). #665 is noted: it extends the job and keeps the stack, the matrix, the three times and the required-check question (#665 issuecomment-7257248449); restate #665's body after #803 merges. **Owed:** the read of #803's PR (a workflow file) when the manager asks. The address and publishable key Action is Ben's, in the queue. The builder's refused docs read (PKCE, tab storage) is not made by the planner without Ben's word in its chat. By 2026-12-12 the go-word trial's count from the manager on #746 and Ben's button (stands, runs again or ends).
8. **Owed to Ben by button, no date:** the rules-file lines for dynasty (a PR on two auditors' lists, the reviewer line, the extra gate paths; text on a ticket, the file is the manager's; tools PR #290's read, issuecomment-7191805581); the waiting-approval pattern for the other hand-run workflows, now that #744 works; the draft advisory's new day once tools PR #211 and the design of tools #295 have merged (#564 issuecomment-7239843007).
9. **The app chain:** check each body once more against `main` before its dispatch (#682, then #676, #663, #664, #665). The after-deadline copy brief has no ticket (#548 issuecomment-7104493151): file it when it is next. #682 and the copy land outside 2026-12-03 to 2027-01-07.
10. **Tools reads:** PR #338 was read at `22beb8a`, no objection (PR #338 issuecomment-7255580159), and merged as `c73b8b2`; the dynasty manager was told. PR #341 (a role with no project may keep a queue of its own; plugin 0.7.2) read at `db369eb`, no objection (PR #341 issuecomment-7256143006); a new head gets a new read, and its merge is a third reason the next boundary is a clear. Coming, when the Tools manager asks: tools PR #352 (the queue tool requires a Session line; parking reference and queue template), read once at its head after PR #341 and PR #348 merge. The Windows check: part 2 measures, then the workflow PR and the tools table of checks come for a read (tools #187).
11. **Parked or held, no action until lifted:** the cut of 2026-11-27 (#746 issuecomment-7219555230): #620, #749, #746; #655's lighter setup; Power BI in backlog (#563, #567, #624, #556, #211, #399, #511, #512); #592 held; #462, #463 (before 2027-05-01), #491 until #454's B5 merges; #683, #687, #604, #590 on Ben's go to the manager.
12. **No ticket yet, noted so they are not lost:** the other steps that match a team by name (from #770's plan); per-league settings on map #658; what a stored `owner` role gives, after the commissioner role; the generator tying every named successor into a held file (PR #734 issuecomment-7217217148); dynasty's stage-builder file against tools PR #270; two stale pointers to the preferences file's renamed heading (`run.ps1` line 11, `CLAUDE.md` line 42, which also lists scraper standards that left root), from the Tools planner's sweep (tools #258 issuecomment-7256343386, a report, the two lines checked by the planner 2026-11-29): **done, PR #799 merged as `e268aa3`**; the consultant line for the manager's rules file.

A lesson kept: before refreshing a brief, read the owner's answers block on its ticket again; read a topic's tickets before writing that something has no ticket; check a first reading against the table before ruling on it. In a grill, Ben reads a whole round laid out in chat (facts, then pros and cons per option, then the recommendation) and answers by typing the question numbers; a pop-up put over the layout hid it from him once (2026-11-29). **A peer missing from `ListAgents` is not a peer that is gone (2026-11-29):** that list holds running processes, and a desktop session with no process running is still a session. Before telling Ben a peer must be started: read the app's session list (`list_sessions`), and send to the peer's `local_...` id from that list. Not yet tried on a peer with no process; say so if it fails. Read the hour with `date -u`, never by guess.

### Waiting on Ben

Two planner entries in the owner's queue, `Session:` 8387f534-64b1-46c0-9b0c-9ea43fce74e5 (re-keyed by the manager, 2026-11-29):

- Send the Fantrax letter and say it went (#429): then record only sent, date and scope, and remind him of the copy for his private correspondence repository.
- Sign the collaboration agreement and say so (#673): then the planner's one-sentence licence PR; #678 waits on it.

Also his: the go for dispatches and every merge word, in the manager's chat.

### Peers

Every peer cleared on 2026-11-28 or 2026-11-29; find each by name.

- dff-central-builder-manager: `7591870c-7365-4c37-8fde-cc90985849f1` (the queue's `Session:` id; a clear changes it). Its app session, which stays across a clear and is the address when its name is not listed: `local_102f2ba0-b400-4be8-a986-c12c63f83f34`.
- personal-assistant: `db3a19a7-8572-4e0a-84a0-226b42a747c3`. It reads only and keeps the Projects boards; board writes are left to it.
- Tools-central-planner: `39d5ae79-2e67-480c-9def-187bfc12eff5` (its notice, 2026-11-29). Tools-builder-manager: id not sent; by name. Two reads will be asked by the Tools manager, each at its PR's head: tools #111 (corrected brief) and tools #351's build (the `owner-queue` mod tracks a role session from its start line; its test reads the two dynasty start lines as merged by PR #795).

### Reads and checks due

| When | What |
|---|---|
| When the manager asks | The read of #520's `--live` PR at its head; the read of b473-history's next round. |
| Before 2026-12-03 | The `02d` switch question; #520 `--live` merged or the playoffs question. |
| By 2026-12-12 | The go-word trial's count on #746, and Ben's button. |
| After 2026-12-03 | The #561 grill (the 2027-28 ledger's new events). Nothing switches between 2026-12-03 and 2027-01-07. |
| Before 2027-03-01 | Every rollover ticket on map #557 is live. |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| With Ben, no date | The #407 grill (point-in-time injury). |

### Decided since the last merged state PR

- #412 Q1: the review work queue lives in the owners' app (#412 issuecomment-7255740635).
- #520 is `Tier: low` for the `--live` switch (#520 issuecomment-7255580495).
- #473: the TE fix lives in `04p`, the table says only what Fantrax pays (#473 issuecomment-7256425844).
- #711: a fixed state branch per role (#711 issuecomment-7256437360).
- #786: the sign-in page is `app.html` at one exact address (#786 issuecomment-7256420601).
- #524: eligibility after Fantrax's last list (2026-11-22) is nflverse's count, for `02d`'s default and the contract lists (#524 issuecomment-7256714121).
- #786: the page reads the commissioner and app admin roles through `app.my_roles` over `shared.caller_roles()`, a schema ticket first (#786 issuecomment-7257127675; #801; PR #802).
- #786: GitHub runs the app's browser tests from the next page PR on, by a job of its own built straight after #786 (#803), not last at #665 (#786 issuecomment-7257243940).
- #794: Ben keeps the repository's auto-delete; after each state merge a role pushes its branch again from `main` (the manager's report, on #794).
- #412 rounds 2 and 3: the write path, the lists, who resolves, the Discord cadence, the build order and the direction (#412 issuecomment-7255877939 and issuecomment-7255958524); confirmed by button, with three planner defaults (#412 issuecomment-7256115656).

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

### The start line

It stands in the role file (`.claude/agents/dff-central-planner.md`, since PR #795) and names the branch `state/dff-central-planner`. No resume prompt is kept here. After a clear: send the manager and the Tools planner the new session id (the manager re-keys the planner's queue entries). Advisory detail goes on no public ticket, state file or commit message.
