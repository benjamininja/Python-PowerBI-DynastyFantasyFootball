# MANAGER — the builder manager's state

The dynasty builder manager's working copy of its state. It links to
the record on GitHub and does not replace it. **Only the newest state is
kept here.** Every earlier block is in this file's git history:
`git log -p -- .claude/memory/MANAGER.md` (trimmed 2026-11-22 on the
owner's button; the last long version is at commit `995f0cf`).

Read order at a start: the role file's list, then this file, then the
main checkout's `NEEDS-OWNER.md` (the one copy the owner's pane reads).

## Standing facts

- **Paths.** Repo root `C:\source\Github\Python-PowerBI-DynastyFantasyFootball`
  (since the tools #235 move; any OneDrive path is stale). Tools repo
  `C:\source\Github\skills-plugins-hooks-agents`. The dispatch script is
  in the session-dispatch plugin's `scripts/` folder.
- **session-dispatch** must be typed by Ben in each session before any
  dispatch, merge, resume or closeout.
- **Merge (since PRs #694 and #703):** one read of
  `gh pr view <n> --json mergeStateStatus,statusCheckRollup`. Every check
  SUCCESS with no conflict is Green. Post a short Green note on the PR,
  merge squash pinned with `--match-head-commit`, then `git pull
  --ff-only` and read CI on main's new commit. `scripts/reproof.py` is
  only for chasing a failure CI shows; its review-finding lines hold row
  keys, so post counts only.
- **Dispatch from PowerShell without `2>&1`:** Windows PowerShell 5.1
  turns git's stderr into a stopping error, and the script fails after
  making the worktree. A re-run reuses the worktree.
- **Closeout:** `claude rm <id>` removes the worktree and the local
  branch. A squash-merged branch with more than one commit shows `+` in
  `git cherry`: check that the branch's files have no diff against main
  instead, and say so to Ben.
- **The Daily Run** is the `etl-daily` GitHub Actions workflow. Its log
  (`gh run view <id> --log`) holds each step's error tail, the same
  text the Discord summary posts.
- **The bot** runs on Ben's PC from `discord_bot`
  (`.\.botvenv\Scripts\python.exe bot.py`) in a terminal tab of the
  manager's session. A clear can close it: check and restart.
- **Ben's standing merge word, each when GREEN:** #616, #623, #597, #626.
  It never covers a parked Decision (an ADR amend, a DROP COLUMN).
- **The reset prompt** is a local file in the owner's profile, outside
  every repository, one per repo and role (tools #217). A new session
  told to read it, with none in its chat, looks there before it rebuilds
  from this file.
- **The queue is edited with the owner-queue command line** (add, remove,
  prune), never by hand for a whole entry. A pane Note is recorded on the
  entry's ticket word for word before the entry is removed.
- **A pane Note is not approval,** even when its words approve. Bring it
  to Ben by button in chat, then act. A tick is not approval of a merge
  either: an entry that asks for a merge is a Decision, so the pane
  writes an Answer, and it never offers the tick as a way to approve.
- **An owner's settings edit** is made by Ben in the main checkout. On
  his word the manager copies the file unchanged to a branch and a PR.
  After that PR merges, restore the main checkout's copy and pull at
  once: git refuses a pull over the same edit left uncommitted.


## CURRENT STATE (2026-11-29, twenty-ninth save, after the compact, first save on the role's own branch; session `7591870c-7365-4c37-8fde-cc90985849f1`)

Done items left this block: their records are on GitHub.

- **Saved:** 2026-11-29 by session `7591870c-7365-4c37-8fde-cc90985849f1`, after a compact. Compacts since the last clear: 1. Ben invoked session-dispatch in this session; a compact keeps it armed.
- **Boundary due.** Tools PRs #326 (owner-queue mod), #338 (session-dispatch 0.7.1) and #341 (session-rules) changed since this session started: by session-rules the next boundary should be a clear. Ben chose a compact; the clear is due at the next boundary. Tools PR #211 (git-guardrails hook, e9270b6) also moved a hook.
- **Heads.** origin/main at `065a7fe` (#798, GOAL-RUN state saves per role), after `9a4b17f` (#796), `a3df887` (#782), `0cd55ad` (#783), `75c8fad` (#792), `aa9c37d` (#634).
- **State branch.** `state/dff-central-builder-manager` (worktree `.claude/worktrees/state-manager`), per GOAL-RUN.md as of #798. The repo deletes a head branch on merge: after a state PR merges, push the branch again from main. The shared `docs/state-2026-11-22` and its worktree `.claude/worktrees/state` wait to be removed at a closeout once #795 merges and the planner has its own branch.
- **Rules in force.**
  - Six required checks. GOAL-RUN.md's closed list merges on Green alone; a ledger change also needs cap-ledger-auditor clean.
  - No-go trial to 2026-12-12 for low and haiku tickets not held or backlog. Under it: #773, #520 and #779, all merged, all went right.
  - venv: full cannot dispatch here: the dispatch config has no setupFull list (Ben's to add if ever needed).

### Next
1. **The #711 move, finish.** PR #798 merged on Ben's word (065a7fe, Closes #794); Ben's word on planner PR #795 relayed to the planner (it merges its own). Once #795 is merged and `state/dff-central-planner` exists: remove the shared branch `docs/state-2026-11-22` and its worktree `.claude/worktrees/state` (Ben's word given for the move), then delete the local reset prompt file.
2. **#473 brief 4, round step 1 (manager's).** Post on #473 the capture-comparison lines for DL, LB and DB under each Offense-group category, Fantrax count and points only, from 02i at `ef4b9f1`. This session lacks the earlier printed block, so make the run again: a temp worktree at ef4b9f1, junctions `.venv` and `data\raw` (cmd /c mklink /J), ETL_STORAGE unset, no Fantrax call; cmd /c rmdir both junctions BEFORE git worktree remove. All 0: wake b473-history (session `24575614-f591-4e0c-a050-0086adf40baa`, dispatched by an earlier session: its resume needs Ben's direct word) with the round (#473 issuecomment-7256425844). Any above 0: tell the planner; the builder stays parked.
3. **#793** (registry move of the four ops.review_* tables): b793-reviewregistry, session `499a9b13-3b9e-4677-84fc-22704b40cfeb`, medium; Ben's two answers built; PR #797 green at 44c0835 (generator: no change). supabase-auditor started at re-proof. Then: supabase-auditor and the generator's output read again; Ben's word merges; post-schema check if DDL. Then message b784-reviewtables (session `03ad6c08-5a3c-4567-85d3-080893ca7a7a`, parked) to take main in and build from its plan.
4. **#786** (Discord sign-in shell, app.html): b786-signin, session `958d93f9-b234-46a5-832b-c2c490402853`, medium, PARKED before code (#786 issuecomment-7256629070): the page cannot read the commissioner or app admin role without a schema change. Three entries are in Ben's queue: the roles read (Decision; recommended a schema ticket for app.my_roles over shared.caller_roles(), named in ADR-0026 first), the project address and publishable key (Action), where the browser run runs (Decision). Relay the answers word for word to b786-signin. The planner was told. When its PR opens, queue Owner Actions 1 to 3 from #786 (the planner's comment before issuecomment-7256420601), with full steps; 4 after Pages deploys. Re-proof: pr-code-reviewer; Ben's word merges.
5. **#520:** after the first scheduled run past a3df887 writes a period from 04m --live, post its counts on #520 and close it.
6. **#780** (medium, PR #772 F2 and F3): Ben's go; before the leave-shadow decision. #781 backlog. #785 (digest, after #792 now merged) and #787 to #790 each on Ben's go, in the planner's order (#412 issuecomment-7256115656). #524 waits on Ben's answer in the planner's chat. #522, #523 on Ben's go.
7. **Tools #193 and #235** (the manager's own): read.

### Waiting
- On Ben (queue): three #786 entries, Session `7591870c-7365-4c37-8fde-cc90985849f1`. "Delete the Fantrax sign-in secrets" (#760), Session `7591870c-7365-4c37-8fde-cc90985849f1`; his answer (delete, spike copies too) is on #760; the old note on it was answered in chat. Planner entries #429 and #673, Session `8387f534-64b1-46c0-9b0c-9ea43fce74e5`.
- On the supabase-auditor's read of PR #797; on the planner merging #795.

### In flight
- Running: b793-reviewregistry (#793, PR #797 at re-proof).
- Parked: b786-signin (#786, on Ben's queue); b784-reviewtables (#784, until #793 merges); b473-history (#473, until step 1 above).
- Open PRs: #797 (b793, re-proof), #795 (planner, role files, Ben's word given), #595 (b589, parked), #563 (b556, Power BI backlog).
- Worktrees (closeout --list): merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 3; no readable HEAD 0; refused for another reason 3; outside the folder 3.

### Peers
dff-central-planner `8387f534-64b1-46c0-9b0c-9ea43fce74e5`; Tools-builder-manager `27099e78-7447-4c65-9f33-826fa09bed48`; Tools-central-planner `39d5ae79-2e67-480c-9def-187bfc12eff5`; personal-assistant `db3a19a7-8572-4e0a-84a0-226b42a747c3`. SendMessage by name.

### Reads and checks due
- Saturday mornings: after Ben's export, run `.venv/Scripts/python.exe scripts/load_fantrax_history.py` and post counts on #770.
- Advisor baseline: security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Before a local full test run, ask Tools-builder-manager for the machine line.

### Decided since the last merged state PR
- PR #798 merged on Ben's word (065a7fe), and his word on #795 relayed; state moved to `state/dff-central-builder-manager`.
- PR #796 merged (`9a4b17f`) on Ben's word; #786 dispatched on Ben's go; Ben chose to keep repo auto-delete and change the #794 text.

## Queue entries raised

- None open.
