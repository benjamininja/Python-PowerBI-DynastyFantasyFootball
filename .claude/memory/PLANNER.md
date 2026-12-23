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

**Saved:** 2026-12-23, about 16:13Z, session c0a44109-4b92-4507-8d55-88794882ad68. Compacted since the last clear: yes, once, by itself, at 16:02Z and 267,240 tokens; the next boundary is a clear. Block: 109 lines, 17,978 bytes, against 300 and 18,000. Read list: about 31,000 bytes. `main` stood at `c325b9d`; its `tests` run: passed. State branch: `state/dff-planner` (worktree state-planner: enter it with `EnterWorktree` to write, leave it with keep; no open state PR. GitHub deletes the branch when its PR merges, so push it again after each merge). The branch still carries the old role file names; read the role file from `main`.

Standing facts: the planner writes nothing in the main checkout except its own queue entries, and those only after tools #142 merges; until then it sends a ready entry to the manager. A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`. Ticket text written in a scratchpad is checked for personal details by eye.

### Next (in order)

**First, `/owner role planner`.** Ben types it right after `/clear` and before the start line, because a slash command waits while a turn runs (tools #351 ends the need). If the chat does not show that it ran, end the first turn after the start-up reads and ask for it. Then work **one Next item per turn**, so that what Ben has queued can run in between (told to Ben, 2026-12-23).

**Keep the context low** (Ben, 2026-12-23: "Unacceptable"; tools #405 issuecomment-7999612026). Two planner sessions in a row compacted by themselves. A new one starts at 90,000 tokens and was at 190,000 three minutes later, from the start-up reads and one PR read. So work by tools #404's rules 5, 7 and 8 now: a long read (a PR, a diff, an ADR, a ticket with many comments) goes to a subagent that returns its findings and the lines they rest on, in about 2,000 characters. A hand-over puts no question to Ben, and no work follows it.

**Claude clears this session itself** (Ben, by button: "Yes, start now"; tools #405 issuecomment-7999744299): after a save that prepares a clear, not after the push of a finished item. It is the turn's last step, once the push is confirmed: the app's `clear_session` tool with `self`. If the app refuses, Ben gets `/clear` to type. The first try was on 2026-12-23: say on tools #405 in one line whether it worked.

**What Stop means** (Ben, by button, 2026-12-23: "Yes, just pause"; tools #351 issuecomment-7999347694): it pauses the running step and is never a no. When his next message does not say what to do with that step, ask him. **Ben has declined no task,** so every item below stands. When he types the start line, that is his go for this list. Send the Tools planner both links with the new session id, so that they become rules.

0. **Two reads that Ben's merges wait on** (asked 2026-12-23, about 15:40Z; started, no verdict posted).
   a. **PR #888 at `59653ef`** (#876), for dff-builder-manager: have a subagent read `3f1c3f7..59653ef` and settle what is left below, check the lines it quotes, then post "no breach" or "plan breach" on the PR and message the manager. **Only this read holds the merge:** Ben's word is "Yes, if no breach" at that head (PR #888 issuecomment-7998989934). Rule whether the one-sentence ADR-0008 amendment stays (#876 does not name that file), and whether the digest that a raising run now sends fits #876. The builder's answer: issuecomment-7998381901. Read so far: the script's change, both ADR lines and the tests. Without the sentence, ADR-0008 decision 12 still says that a failed run posts the same day. The digest is the weekly one, once per digest week. The docstring of `weekly_digest` still says that a raised run posts none. Left: 39 of 149 notify and run-log tests failed in a copy with no `data/` folder, while CI passes at the head; confirm the cause in a copy that has `data/`.
   b. **Tools PR #412 at `f3ca30a`** (tools #353, gate text of both skills), for tools-builder-manager: "no breach" or "plan breach" on the PR, then one line back. Read so far: the diff makes the ticket's text changes and adds its test. Left: the word exact elsewhere in the plugin, and the plugin version on tools `main`, which moved to `d135029`.
1. **Start the ETL and the app manager** (#884). Ben's yes: issuecomment-7997219948. The order of the work and both first Next lists are posted: issuecomment-7998651855. Read free memory first (floor 7 GB; 9.3 GB at 15:40Z; a manager takes about 1.1 GB). Start each with `start_session` (`user_asked`, `fresh`) and the start line in `.claude/agents/dff-builder-manager.md` on `main`: `dff-etl-manager` with lane etl, then `dff-app-manager` with lane app. Tell each to end its first turn right after its start-up reads (told to Ben, 2026-12-23), so that Ben's `/session-dispatch-managers-build-review:session-dispatch` goes in without a wait. Add both to Peers, and tell dff-builder-manager that they run, so that it hands over PR #887.
2. **Restate #867's body** from its last comment (issuecomment-7997771235); the app manager may not dispatch it before. Then **#663's:** it still calls #670 and #675 unmerged, starts "after #682", says `venv: yes` and bars a merge in the freeze. Ben's go is on both.
3. **To Ben by button: the plan for one PR on `.claude/agents/dff-builder-manager.md`** (findings 1 and 2, #884 issuecomment-7998652745). `RESUME.md` in item 4 of the read list, and #164 and #166 in item 6, are read only when a step needs them; lines 38 and 77 also name `RESUME.md`. After his yes: one document review, then his merge word.
4. **File two tickets.**
   a. **Reinvestment:** bylaws 11.2 adds a bought tier to the cap, the code subtracts it. Evidence and places: #864 issuecomment-7997771324. No team bought one, so no figure is wrong. Advice: medium, `lane:etl`, milestone Fixes and gaps, a dated note in ADR-0016, `cap-ledger-auditor`.
   b. **The age of each published table:** medium, `lane:etl`, a Review check with a limit in days per table in `docs/data_model.yml`, named in the weekly digest; after PR #888.
5. **#551 and #93 brief 5: a ledger that needs no hand load.** #551 (high) builds the moves from public snapshots. Ben's go of 2026-11-14 is for one scoping session, after the Change Poll (#93 brief 5). The Change Poll is not built, and #551's premise, the `04t` pull with a sign-in, ended with #760. Read both again and bring Ben the choice: hand loads, or this.
6. **#559 and #553 to Ben for a go.** Read 2026-12-23: neither has a `venv:` line, and their `Profile:` stands in the last line. Check both against `main`, put the header lines in form, then ask. They follow #558's briefs and must be live by 2027-03-01. A rollover also needs a hand load after March 1 (#557 issuecomment-7997688675).
7. **Read these again and give each a place or a hold:** #111, #428, #552, #719, #720. No board line named them until 2026-12-23. Then read #749's and #521 to #523's lines on the freeze for the same error: ADR-0024 and #429 Q8 bar a switch, not a build.
8. **#429, the hand load.** Ben renames the two transaction downloads to the loader's pattern and puts them in the raw folder; then the shadow load runs (#761). **The main checkout has no `data/raw/` folder (seen 2026-12-23): ask Ben by button where the two downloads are before he gets the steps.** The shadow load writes nothing to the store, so it waits on nothing. **No `--write` before #879** (issuecomment-7993304306); the first real write is Ben's decision. The Fantrax support ticket had no reply at the last check.
9. **PR #889 merged 2026-12-23 as `385f7ca`** (#524 is closed), so #558 brief 2 may start. At the next Daily Run `minor_contract` goes from 99 to 126 findings (28 new, 1 cleared); that is expected. This planner did not read ADR-0019's last paragraph at the final head: read it on `main`.
10. **The order of the PRs that edit `CLAUDE.md`:** #682 (PR #887), then #633, then #895.
11. **PR #865** (draft, branch `docs/contributors`, Refs #673): Ben sends it to SpunkyLlama, who posts `I accept the terms in CONTRIBUTORS.md.` from his login; check that comment's author, then ask for Ben's merge word at its head. No comment on it at 2026-12-23. After the merge: #673 closes when the partner's two repositories carry the pointer lines; #678 waits for the merge and `fantasy-baseball-etl`'s `LICENSE` line. The repository listed two collaborators on 2026-12-23; whose the second login is was not read (#673 issuecomment-7439408210).
12. **Clears and late messages** (Ben's request, 2026-12-23): with the Tools planner on tools #351 (issuecomment-7992894441); the clear alarm is tools #400, being built. Until a rule says otherwise, a peer's message that comes after this session's hand-over waits for after the clear, and Ben is told in one line.
13. **#851:** the manager posts the first scheduled run on 3.15 and closes it; if it fails, look at `nflreadpy` 0.2.0 first (issuecomment-7991833338). **#93:** the dead-man's switch waits until February (issuecomment-7994210618).
14. **The coupling of `02j` (nflverse) to `04p` (fantrax_core)** is undecided (#848 issuecomment-7913128590). Raise it by button if fantrax_core holds nflverse again; advice: move `02j` into fantrax_core.

**Items 15 to 19 were last checked against the record on 2026-11-29 or 2026-12-05, except where a line says otherwise. Read each again before acting.**

15. **The review queue builds** (#412 issuecomment-7256115656): #788, then #789 (its PR merges with #788's page, not before; restated in issuecomment-7260840634), then #790, whose PR the planner reads (a workflow file). **#826** (medium): two migration PRs can merge in the order that breaks the push; the planner reads its PR.
16. **#473 brief 4:** the fix goes in `04p` (issuecomment-7256425844), which #558 brief 4 also changes. First the manager posts the capture lines for DL, LB and DB; any that pays above 0 parks. The comparison of captures must be re-scoped, since the raw files were lost with the old PC; b473-history's pushed commits are in draft PR #827. After the run: the planner's read, then the figures to Ben, laid out in chat, on whether the bar tightens (issuecomment-7243906914). **#522 and #523** need `Profile:` and `venv:` lines as lines of their own before a dispatch; both wait on brief 4, and #523 also on #521. The Close check's 0.01 against #522's threshold is Ben's, before #522's switch (#522 issuecomment-7256287413).
17. **After #879:** the leave-shadow decision for Ben comes once the ledger's gone 13 are 0 or explained (#770 issuecomment-7243792330), the cap-ledger-auditor reading first. The seed held 0 two-team names (#819 issuecomment-7260501023), so no store for a per-row answer is needed now. #781 (backlog) after #749.
18. **The app chain** (GM Desk, design at #791 issuecomment-7917403864): PR #887 is not read by the planner (the manager has not asked). Its smoke test needs the 2027 deadlines in `ops.choice_deadline`. #663 and #664 each name their new action in `ROLE_OWN_ACTIONS` (#806). At #665: its body again, its plan's question 4, its PR, then the required-check question to Ben. The after-deadline copy brief has no ticket (#548 issuecomment-7104493151): file it when it is next.
19. **Not ready for Ben yet:** the waiting-approval pattern for hand-run workflows (#746 issuecomment-7244391153); the draft advisory's new day, after tools #295 (#564 issuecomment-7239843007). A new detail of an open gap goes in the tools repository's second draft advisory, never the first, which is full (#564 issuecomment-7260528321).

**No ticket yet, noted so they are not lost:** the other steps that match a team by name (#770's plan); per-league settings (#658); what a stored `owner` role gives; the generator tying every named successor into a held file (PR #734 issuecomment-7217217148); dynasty's stage-builder file against tools PR #270; the consultant line in `GOAL-RUN.md`.

**At filing, always:** a new ticket gets a milestone, and one filed from a map is linked as that map's sub-issue (#814 issuecomment-7259063888).

### Lane board

Read 2026-12-23. The order inside each lane, and why, is at #884 issuecomment-7998651855. Bring the board to Ben at each check-in.

| Lane | In flight | Ready | Waiting, and on what |
|---|---|---|---|
| etl | PR #888 (dff-builder-manager's to the end) | #558 briefs 4 and 2; on Ben's go: #590, #826 | PR #888: #413, then #879, #558 brief 5, #683; #558 brief 3 (after #879); #857; Next 5 to 7; #789, #790 (after #788); #484; #392 to #395 (after #391); #396 (February); #403 (July). Held: #462 to #464, #478, #491 (#454's B5). Backlog: #529, #592, #620, #679, #687, #749, #781, #877 |
| app | PR #887 (built; merges from 2027-01-08) | #279, #788 | #867, #663 (Next 2); #868, #664, #665, #485; #869 (after March 1); #398 (the #407 grill); #875 (February). Backlog: #676, #677, #680, Power BI (#563, #567, #624, #556, #211, #399, #511, #512) |
| docs | none | none | #633 (after PR #887); #864 (Ben takes it up); #151 (map) |
| general | none | none | Next 3; #814 (tools #366: restate it, name its five Featured again; until then no dynasty session writes a board); #746; #681, #895 (backlog); #673 (the partner); #564, #452, #237, #162 (standing) |

### Waiting

**On Ben.** dff-builder-manager's clear was due; not checked since. No queue entry. By hand: the league notice about the bot's downtime, PR #865 to SpunkyLlama, the two downloads (Next 8), the allow rule of #568 (issuecomment-7996478874). His word to delete: worktree `p884-lanes` (merged, the planner's), branch `state/dff-central-planner`, and dotclaude's `memory/vscode-open` and `config/settings-dispatch`.

**On others.** dff-builder-manager (its state at `2bc8d27`; PR #896 merged as `c325b9d`): PR #888's merge, its findings 3 and 4 (#884 issuecomment-7998652745), and the close of #655 and #853. It, tools-builder-manager and personal-assistant had their messages of this save. Tools PR #401 and builds #142 and #351. No background task runs.

### Peers

Find each by name; send to the `local_...` id.

- dff-builder-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025 (waits for its next clear, 2026-12-23).
- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03.
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (queue id b6618c62-9588-43ee-8df5-ccb2bd90ee1a).
- tools-owner-queue-manager: local_cebbdac0-e37f-4974-91ef-046c7178ad30 (queue id a7b20232-f302-4f52-8825-0f0e11df6df9).
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a.
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a.

### Reads and checks due

| When | What |
|---|---|
| After each clear, until tools #351 | Ben types `/owner role planner` in this chat, before the start line (tools PR #372 merged as `cf60e83`). |
| When tools #401's PR merges | Dynasty's lane text moves onto the shared text (#884). |
| When the manager or the Tools manager asks | The PRs of #790 and #826; tools #351's build, tools #187's workflow PR; tools PR #414 (tools #380), once its review round closes. |
| By 2027-01-18 | The second go-word trial's count on #746, and Ben's button. |
| From 2027-01-08 | PR #887, then #788 with #789, and #867. |
| By 2027-01-31 | #558 brief 5 is on `main`: Fantrax can renew the league on any day in February. |
| February 2027 | #875, the bot's host, by button; #396. |
| Before 2027-03-01 | Every rollover ticket on map #557 is live. |
| Before the 2027 trade deadline | The #560 grill (the 2028 ladder). |
| With Ben, no date | The #561 grill (the 2027-28 ledger's new events); the #407 grill (point-in-time injury); #864 (bylaws and money). Before any baseball or basketball build, with #678: one repository and database for every league, as the partner's record wants (SpunkyLlama/fantasy-baseball-etl#65), or two of each, as Ben answered on #658. |

### Decided since the last merged state PR

PR #852 merged 2026-12-23 as `e81a5a0`; the list was emptied then.

- 2026-12-23: the dead-man's switch waits until February (#93 issuecomment-7994210618).
- 2026-12-23: four lanes, and an ETL, an app and a docs manager beside the builder manager (#884 issuecomment-7994882600).
- 2026-12-23: ten finished tickets closed: #136, #138, #333, #339, #344, #459, #474, #639, #643, #686 (#884 issuecomment-7995112003).
- 2026-12-23: #589 goes from medium to low (issuecomment-7995587990); #637 restated without `CLAUDE.md`; #408 goes on its own (issuecomment-7995588068). The planner's.
- 2026-12-23: on #876, the run before is the last `daily` run; on #524, nflverse's count stands for a player Fantrax had dropped (PR #888 issuecomment-7995861427, PR #889 issuecomment-7995862624). The planner's.
- 2026-12-23: the nine findings on the lane text are ruled (PR #890 issuecomment-7996828684). The planner's.
- 2026-12-23: the reference notes move to `docs/reference/` (#633 issuecomment-7996499921); the trade card shows next season's room (#279 issuecomment-7996500741); #359 and #545 closed.
- 2026-12-23: ETL and app managers start first, and one go for #879, #413, #867 and #788 (#884 issuecomment-7997219948); one go for #558 briefs 2 to 5 (issuecomment-7997771251); the team page without deferrals (#867); no tier was bought (#864). Ben's.
- 2026-12-23: on #558, a season hold does not fail the run, and a hand load refuses to write during it (issuecomment-7997687634). The planner's.
- 2026-12-23: the order of the work, and who holds PRs #887, #888 and #889 (#884 issuecomment-7998651855); #413 before #879 (#413 issuecomment-7998652743). The planner's; Ben can change the order.
- 2026-12-23: the six start-packet findings are ruled, and #895 is filed (#884 issuecomment-7998652745). The planner's.
- 2026-12-23: Stop pauses the running step and is never a no (tools #351 issuecomment-7999347694). Ben's.
- 2026-12-23: this planner clears its own session after a save that prepares a clear (tools #405 issuecomment-7999744299). Ben's.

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
