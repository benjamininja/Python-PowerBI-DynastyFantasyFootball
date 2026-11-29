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


## CURRENT STATE (2026-11-29, twenty-seventh save; session `7591870c-7365-4c37-8fde-cc90985849f1`)

Done items left this block: their records are on GitHub.

- **Saved:** 2026-11-29 by session `7591870c-7365-4c37-8fde-cc90985849f1`, first save after the clear. Ben invoked session-dispatch in this session.
- **Heads.** origin/main at `aa9c37d` (#634, state PR, merged on Ben's word 2026-11-29), after `65694a1` (etl-daily data, wk 12) and `8aaaf1b` (#777).
- **State branch.** The repo deletes a head branch on merge, so `docs/state-2026-11-22` left the remote at #634's merge. The state worktree keeps it locally, with origin/main merged in; this push recreates it on the remote. The planner shares the branch.
- **Rules in force.**
  - Six required checks. GOAL-RUN.md's closed list merges on Green alone; a ledger change also needs cap-ledger-auditor clean.
  - No-go trial to 2026-12-12 for low and haiku tickets that are not held or backlog. Dispatched under it: #773 (b773-keepids), went right.

### Next
1. **#473 brief 4 (b473-history, session `24575614-f591-4e0c-a050-0086adf40baa`, medium, dispatched by session `10ea8a98`; any stop, resume or closeout needs Ben's direct word; branch worktree-b473-history, head `ef4b9f1`, part 2 uncommitted).** Parked on the planner's TE ruling (#473 issuecomment-7244388593). On the ruling, relay the next brief. Its PR touches docs/data_model.yml: supabase-auditor reviews, Ben's word merges.
2. **--live for 04m (#520).** Condition met (#520 issuecomment-7244325722). Dispatch on the planner's brief; Ben's word merges; before 2026-12-03. Check #764 issuecomment-7240955453.
3. **PR #777's four advisories** (#777 issuecomment-7244237445): planner disposes.
4. **#522**, then **#523**, then **#524**, each on Ben's go.

### Waiting
- On Ben: "Delete the Fantrax sign-in secrets" (#760), Session `7591870c-7365-4c37-8fde-cc90985849f1`. Ben's answer (delete, spike copies too) is on #760; the hand step remains.
- Planner's entries #429, #412, #673, re-keyed to `8387f534-64b1-46c0-9b0c-9ea43fce74e5`.
- On the planner: the #473 TE ruling, the #520 --live brief, the #777 advisories (promised in one message).

### In flight
- b473-history (above), parked.
- Open PRs: #595 (b589, parked), #563 (b556, Power BI backlog).

### Peers
dff-central-planner `8387f534-64b1-46c0-9b0c-9ea43fce74e5`; Tools-builder-manager `27099e78-7447-4c65-9f33-826fa09bed48`; Tools-central-planner `ad27c4f7-ccae-4f9d-aab0-2be31444a3f3`; personal-assistant `9892259d-36fe-4e53-a301-2cfcac1df068`. SendMessage by name.

### Reads and checks due
- Saturday mornings: after Ben's export, run `.venv/Scripts/python.exe scripts/load_fantrax_history.py` and post counts on #770.
- Advisor baseline: security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Before a local full test run, ask Tools-builder-manager for the machine line.
- Tools PR #326 moved the owner-queue mod (4ca097d, 2026-11-29): a closeout-pull notice of a mod change, so the next boundary is a clear.
- The local reset prompt is kept until the planner says the role file carries the new start line.

### Decided since the last merged state PR
- PR #634 merged (`aa9c37d`) on Ben's word, 2026-11-29 (#634 issuecomment-7255530263).

## Queue entries raised

- None open.
