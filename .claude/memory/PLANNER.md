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

**Saved:** 2026-11-29 17:02Z by the machine's clock (`date -u`), session 35aa613c-ab5b-4a03-9821-37f33e4181d7, PREPARED FOR A CLEAR at Ben's ask (the session began after the clear of 2026-11-29, about 14:34Z, and compacted twice). Compacts since the last clear: 2. **The boundary is a clear:** the Tools manager's pull notice of 2026-11-29 says the `owner-queue` mod changed (tools PR #348, `7bbe295`). No background task is running. No question of the planner's is open with Ben. **State branch: `state/dff-central-planner` only** (worktree state-planner). The session's working folder is the main checkout, where the planner writes nothing but its own queue entries. At start-up the main checkout stood at `522309b`, behind `origin/main` (`e268aa3`, `7003d2a`): the pull is the manager's at a closeout. The old shared worktree `state` (branch `docs/state-2026-11-22`) is free to remove, and the manager is told. A worktree this file did not list was seen at start-up, metadata-principles (branch `docs/planner-state-7`): not checked; it is removed only on Ben's word. **Planner PR #818 is open** (docs only: ADR-0026 names the review queue's functions, views and decision table; Ben's button, #787 issuecomment-7259371488). It waits for the manager's Green check and Ben's merge word; its worktree is planner-adr-787 (branch `docs/adr-0026-review-queue-names`). PR #813 (docs only: `CLAUDE.md` names the owners' app in three places, ADR-0025's dashboard line names Confirm email; Ben's button, #786 issuecomment-7258121402) merged as `d9f3583` on Ben's word in the manager's chat; its branch and worktree are removed (read on GitHub and in the worktree list, 2026-11-29). PR #810 (one sentence of `mrp-dff-code-review`, Refs #805) merged as `7b65367` on Ben's word in the manager's chat; its branch and its worktree are removed (read on GitHub and in the worktree list, 2026-11-29). Planner worktrees: state-planner and planner-adr-787 (the manager removes the second at PR #818's closeout). The last scheduled `etl-daily` run is 2026-11-28 18:55Z (success); none since PR #782 merged (#520's counts wait for it). A new worktree needs a light environment before its first commit, or the PII hook fails: `<main checkout>/.venv/Scripts/python.exe -m venv --without-pip .venv`. `scripts/check_pii.py` reads only files inside the repository, so ticket text written in a scratchpad is checked by eye. This block holds open items only.

### Next (in order)

1. **The review queue builds (grill #412, record #412 issuecomment-7256115656).** All medium. #793 is merged (PR #797, `46fa9a1`). #784 is merged (PR #800, `f525b44`). #787 is dispatched (b787-reviewread) and its plan is parked for the planner's read before any migration (#787 issuecomment-7259215835: six open points, the first whether an ADR amendment comes before the build, since ADR-0026 decision 10 point 1 asks that a new `shared` function be named in an ADR first). **Read 2026-11-29, no breach** (#787 issuecomment-7259337514): points 2 to 6 are accepted, point 3 with two conditions (the trigger's key columns come from the registry; every `row_key` value is a JSON string); point 1 by Ben's button: planner PR #818 names the functions in ADR-0026 before the build. The builder is parked until PR #818 merges, and the manager is told. **Owed at the build PR:** see that the two conditions and the new rows of `tests/role_phase_action.csv` are in; the supabase-auditor reads it. #786 sign-in is merged (PR #809, `5da6a1c`; by the manager's report its Owner Actions 1 to 3 are in Ben's queue and the smoke test follows the Pages deploy). Then #785 digest, #787 read and decision write, #788 page, #789 apply steps, #790 scheduled check. **Ben's go** (the manager's report, 2026-11-29, in the manager's chat) covers #780, #785, #787 to #790, #522 and #523, in the planner's order; #785 is dispatched (b785-digest). #787 and #789 read `venv: light` since 2026-11-29 (#787 issuecomment-7258846528, #789 issuecomment-7258846932): neither changes a package list, and #787's body is checked against `main` at `05db733`. **Owed:** check #789's body when #787 merges (the manager is asked to say so); #789's PR merges with #788's page, not before. **For later briefs:** `venv: full` cannot dispatch until Ben adds a full setup list to the dispatch config (the manager's report, 2026-11-29). **Owed:** the read of #787's plan when it parks; the read of #790's PR (a workflow file); order #785 against #137 if its find-out says so. **Done 2026-11-29 after #786 merged:** #682's body is restated against `main` at `7b65367` (less the sign-in, `venv: light`, no change under `.github/`, no new redirect address, browser tests added, the reviewer by the path test); **#811** is filed (`Tier: low`) for review advisory F1 of PR #809 (wording only; not at the same time as another ticket that edits `app.js`); the docs check is on #786 (issuecomment-7258085440): `CLAUDE.md` is stale in three places and ADR-0025's dashboard line lacks Confirm email, both given to the sign-in by ADR-0025's Consequences and both carried by #682's body as a fallback. Ben chose a planner PR now: PR #813, merged as `d9f3583`; `main` holds both lines. #786's live smoke test passed on 2026-11-29, after the exposed-schema save (the manager's record, #786 issuecomment-7258588348): #682 is no longer blocked on it. #791 is the owner-led grill on the app's direction (league management): hold it with Ben when he asks.
2. **#806, the `read_my_roles` row** (the planner's ruling on #801's find-out 3, #801 issuecomment-7257585913; Ben is told in chat). #801 is done: PR #804 merged as `01d9799`. **Done:** PR #808 merged as `39339e2` after the planner's read at `cfb6965`, no breach (PR #808 issuecomment-7257863320), and #806 is closed. Carried to item 9: #663 and #664 name their actions in `ROLE_OWN_ACTIONS`, and #663 rewords the comment above it.
3. **#805, two lines for `GOAL-RUN.md`: answered by Ben by button, 2026-11-29** (#805 issuecomment-7257555251). The code reviewer reads a PR wider than an auditor's list, with the auditors' files named in its packet; a script a workflow file or the hook configuration names keeps Ben's merge word. It is in `GOAL-RUN.md` since PR #807 merged (`29ffd9e`), and #805 is closed. The check owed found one stale sentence in `mrp-dff-code-review` section 4 (#805 issuecomment-7257713586); planner PR #810 replaced it and is merged (`7b65367`). **Done; what stays:** from now on a brief's reviewer line follows the path test.
4. **#473 brief 4: Ben chose the fix in `04p`** (a rule row only where the category's group covers the position's side of the ball); the round for b473-history is posted (#473 issuecomment-7256425844). Its first step is the manager's: post the capture lines for DL, LB and DB under the Offense-group categories; any that pays more than 0 parks. Then the build in `04p` and `02i`, the manager's one run, and the figures here. **Owed after the run:** the planner's read; the new figures to Ben, laid out in chat: whether the bar (1 point plus 5 percent, 90 percent, 2 percent; #473 issuecomment-7243906914) tightens. The PR changes a published table and merges on Ben's word after the planner's read. Before #522 dispatches: its brief says a team figure stands as stored and a per-player figure is never a sum over teams. Ben's go for #522 and #523 is given (the manager's report, 2026-11-29); both still wait on #473 and both lack `Profile:` and `venv:` lines, so the planner restates each before its dispatch. #523 also waits on #521, which is open and not in that go; #554 closed on 2026-11-28.
5. **#520 `--live`:** `Tier: low` with its brief (#520 issuecomment-7255580495). PR #782 is merged. #520 closes when the first scheduled run after it has written a period from the new step and the manager has posted its counts; the planner reads those counts. On #522 (issuecomment-7256287413): period 11 on stays `closing` until per-player points are back, and the Close check's 0.01 against #522's threshold is a decision for Ben before #522's live switch. Target before 2026-12-03; if it slips, ask Ben by button about switching in the playoffs.
6. **The hand load:** #779 is closed (PR #783). Open: #780 (medium, `Profile: none` and `venv: light` since 2026-11-29, #780 issuecomment-7258846090; Ben's go is given by the manager's report; PR #772's F2 and F3, count first). Its count is 0 and PR #816 is parked on review finding F1 (no fix fits the `name_clean` grain). Ben chose, in the queue and by button: the crosswalk may hold two teams for one name, and such a name always goes to his list, answered per row (#780 issuecomment-7259307438). **Owed now:** file that ticket (medium, a migration, the supabase-auditor's list, milestone Contracts and rollover), saying whether its builder reshapes PR #816's branch or starts from `main`, and tell the manager its number; #780 and PR #816 stay open until then, #781 (low, backlog, after #749). After #780: frame the leave-shadow decision for Ben once the ledger's gone 13 are 0 or explained (#770 issuecomment-7243792330), with the cap-ledger-auditor reading the ledger side before any real write, and with it the question whether the hand load's first real write may happen during the playoffs.
7. **Dated and waiting on a go:** #524 (nflverse after Fantrax's last list; #524 issuecomment-7256714121) is restated as the brief (medium, Profile none, `venv: light`, cap-ledger-auditor at re-proof) and waits for Ben's go to the manager. **#803** (the browser job; medium, Profile none, `venv: light`; not a required check) was dispatched on Ben's go; PR #812 was read by the planner at `1315442`, no breach (PR #812 issuecomment-7258346741), and **merged as `85c91db`** (read on GitHub, 2026-11-29 15:58Z). **Done 2026-11-29:** #665's body is restated against `main` at `05db733` with the read's three notes (#665 issuecomment-7258616358): it extends `app-browser.yml` and creates no workflow, `venv: light`; the two cells of `GOAL-RUN.md`'s table of checks are in by the manager's PR #815 (`05db733`). **Owed for #665:** check its body once more at #682's, #663's and #664's merges; answer its plan's question 4 (whether `requirements.txt`, `tests/conftest.py` or `pyproject.toml` joins the paths filter); read its PR (a workflow file) and propose the `app-browser` row's new cells there; then the required-check question to Ben by button, with the three times and the three notes. The builder's refused docs read (PKCE, tab storage) is not made by the planner without Ben's word in its chat. By 2026-12-12 the go-word trial's count from the manager on #746 and Ben's button (stands, runs again or ends).
8. **Owed to Ben by button, not ready yet (read 2026-11-29):** the waiting-approval pattern for the other hand-run workflows is parked with #746 until Ben lifts the park (#746 issuecomment-7244391153); the draft advisory's new day waits for the build of tools #295: Ben approved its design on 2026-11-29 (tools #295 issuecomment-7257949311, the Tools planner's report), the build follows one short revision, and the Tools planner says when its PR merges; the advisory stays a draft with no date (tools PR #211 is merged; #564 issuecomment-7239843007).
9. **The app chain:** check each body once more against `main` before its dispatch (#682, restated 2026-11-29 and read again if #788 merges first; then #676, #663, #664, #665). #663 and #664 each add a row to the role table: say in each that an action a role holds past a stranger is named in `ROLE_OWN_ACTIONS` (#806). The after-deadline copy brief has no ticket (#548 issuecomment-7104493151): file it when it is next. #682 and the copy land outside 2026-12-03 to 2027-01-07.
10. **Tools reads, when the Tools manager asks:** tools PR #352 (the queue tool requires a Session line), read once at its head now that tools PR #348 is merged (`7bbe295`, 2026-11-29; PR #352 stood open at `04e2db3` that day), when the Tools manager asks; tools #111 (corrected brief); tools #351's build (the `owner-queue` mod tracks a role session from its start line). The Windows check: part 2 measures, then the workflow PR and the tools table of checks come for a read (tools #187).
11. **Parked or held, no action until lifted:** the cut of 2026-11-27 (#746 issuecomment-7219555230): #620, #749, #746; #655's lighter setup; Power BI in backlog (#563, #567, #624, #556, #211, #399, #511, #512); #592 held; #462, #463 (before 2027-05-01), #491 until #454's B5 merges; #683, #687, #604, #590 on Ben's go to the manager; #814 (board 2's set-up) until tools #365 and tools #366 merge.
12. **No ticket yet, noted so they are not lost:** the other steps that match a team by name (from #770's plan); per-league settings on map #658; what a stored `owner` role gives, after the commissioner role; the generator tying every named successor into a held file (PR #734 issuecomment-7217217148); dynasty's stage-builder file against tools PR #270; the consultant line for the manager's rules file.
13. **The Projects boards (tools #357, the personal-assistant's work on Ben's ask):** the dynasty planner's one comment is posted (tools #357 issuecomment-7257698803): six tools tickets taken for the dynasty board (193, 215, 235, 349, 351 and 295), nothing either way with Dugout Standard, PRs off the board, auto-archive after a month. What Featured means is advice there (an outcome for league owners, at most five) and Ben's to decide in the assistant's batch. Round 2 (the assistant's report: Ben decided by button on 2026-11-29, Featured on all boards, at most five): the planner's five for board 2 are #788, #785, #520, #473 and #682 (tools #357 issuecomment-7258085814). When one closes, name the next owner-facing ticket when asked. **Round 2 changed** (the assistant's report, on tools #357 issuecomment-7258357173; the planner saw none of Ben's buttons): each planner owns its board's content, and its manager or a builder runs `tools/board.py` on it; the assistant starts up and audits. Board 2's set-up is **#814** (`Tier: low`, held): a Featured field and five views. It waits on tools #365 (the script's new actions) and tools #366 (the rule text, rule only after Ben reads it at its plan gate), both open on 2026-11-29. **Until both have merged no dynasty session writes a board. Owed then:** restate #814 (who runs it, the exact commands, the proof, and a sixth view, No initiative) and name the five again. **Milestones, 2026-11-29:** the assistant reported Ben's button that a ticket's initiative is its milestone; on Ben's button in the planner's chat every open ticket now holds one (#814 issuecomment-7259063888 the plan, issuecomment-7259135428 the read back): nine new milestones (Review queue, Owners' app, Contracts and rollover, Multi-sport, Sources, Baseline, Fantrax exit, Power BI, Fixes and gaps), and Stage A and Stage B are closed. **From now on each new ticket gets a milestone when it is filed.**

Lessons kept: before refreshing a brief, read the owner's answers block on its ticket again; read a topic's tickets before writing that something has no ticket; check a first reading against the table before ruling on it. In a grill, Ben reads a whole round laid out in chat (facts, then pros and cons per option, then the recommendation) and answers by typing the question numbers; a pop-up put over the layout hid it from him once (2026-11-29). One or two single decisions, laid out above the pop-up, went through by button the same day. **A peer missing from `ListAgents` is not a peer that is gone:** read the app's session list (`list_sessions`) and send to the peer's `local_...` id. Read the hour with `date -u` right before writing a time into a record, never by guess (two comments were corrected for it on 2026-11-29). After the clear the queue's `Session:` lines still named the old id at 14:36Z and named the new one at 14:48Z, after the planner's message to the manager; which of the mod and the manager re-keyed is not checked. The Write tool saves CRLF line ends on this machine: strip them (`tr -d '\r'`) before a body file goes to GitHub.

### Waiting on Ben

Two planner entries in the owner's queue, `Session:` 35aa613c-ab5b-4a03-9821-37f33e4181d7 (re-keyed, read 2026-11-29 14:48Z):

- Send the Fantrax letter and say it went (#429): then record only sent, date and scope, and remind him of the copy for his private correspondence repository.
- Sign the collaboration agreement and say so (#673): then the planner's one-sentence licence PR; #678 waits on it.

Also his: the go for dispatches and every merge word, in the manager's chat.

### Peers

Find each by name; the ids below are from 2026-11-29 and a clear changes them.

- dff-central-builder-manager: its app session, which stays across a clear, is `local_102f2ba0-b400-4be8-a986-c12c63f83f34` (its message of 2026-11-29 came from it). The queue's `Session:` id on its own entry was `7591870c-7365-4c37-8fde-cc90985849f1` at 14:48Z.
- personal-assistant: reads only and keeps the Projects boards; board writes are left to it.
- Tools-central-planner and Tools-builder-manager: by name.

### Reads and checks due

| When | What |
|---|---|
| When the manager asks | The read of b473-history's next round; the read of #790's PR. |
| At #682's, #663's and #664's merges | Check #665's body once more, before its dispatch. |
| Now, not started | File the team-name crosswalk ticket, #780's follow-up (item 6). |
| When PR #818 merges | Nothing more for the planner; the manager releases #787's builder. |
| Before 2026-12-03 | #520 `--live` has written a period, or the playoffs question goes to Ben. |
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
- #805: a PR wider than an auditor's list, or on two lists, is read by the code reviewer with the auditors' files named in its packet; a script a workflow file or the hook configuration names keeps Ben's merge word (#805 issuecomment-7257555251).
- #801 find-out 3, the planner's ruling from ADR-0026 decision 7: `read_my_roles` joins the role table by #806 (#801 issuecomment-7257585913).
- #805: Ben asked by button for a planner PR on the one stale ruleset sentence (#805 issuecomment-7257713586; PR #810).
- #786: Ben asked by button for a planner docs PR now on `CLAUDE.md`'s app lines and ADR-0025's Confirm email line (#786 issuecomment-7258121402; PR #813).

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
