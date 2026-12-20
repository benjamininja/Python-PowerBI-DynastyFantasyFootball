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
- **Closeout:** the plugin's `scripts/closeout.py`, a dry run and then
  `--apply`, removes the worktree and the branch. `claude rm <id>` comes
  only after it printed `removed`.
- **The Daily Run** is the `etl-daily` GitHub Actions workflow. Its log
  (`gh run view <id> --log`) holds each step's error tail, the same
  text the Discord summary posts.
- **The bot** runs on Ben's PC from `discord_bot`
  (`.\.botvenv\Scripts\python.exe bot.py`) in a terminal tab of the
  manager's session. A clear can close it: check and restart.
- **Ben's standing merge word, each when GREEN:** #616, #623, #597, #626.
  It never covers a parked Decision (an ADR amend, a DROP COLUMN).
- **A commit message or PR text never says `fix #N` or `close #N` for a
  ticket that stays open,** not even after `does not`: GitHub closes it
  at the merge (#848, 2026-12-20).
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

## Current

**Saved:** 2026-12-20, End of Day, session `2b4c1bd1-7132-4384-9a0f-17bf9327944a`, prepared for a clear. Compacts since the last clear: 1; the clear sets it to 0. After the clear Ben types the `session-dispatch` command again before any dispatch, merge or closeout. The last manager's own save (2026-11-29) is in this file's history at `657c30d`; what was still open in it is carried below and marked where it was not re-checked.

### Next (in order)

1. **#848** (medium): PR #856 is merged as `916f4f8`, its builder is closed out, and the ticket is open again (issuecomment-7889055406). Read the first `etl-daily` run that started after 2026-12-20 15:06 UTC (none had by 15:45 UTC; the cron is 11:17 UTC and starts hours late). If the `nflverse` Chain passed, post its counts on #848 from the published tables (the run's log does not show the blank counts) and close it. The run can still be red for `fantrax_core` (#849). If `nflverse` is held again, post the error and tell the planner.
2. **The dispatch config** (#655): Ben saved the light `setup` list and a new `setupFull` list in the main checkout on 2026-12-20. The file is uncommitted: on his word, copy it unchanged to a branch and a PR. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
3. **#859** (low, profile none, light): four small gaps from PR #856's review. After #848 closes, on Ben's go.
4. **#849** (medium): waits for the football key. Ben sent the request on 2026-12-20 and stores the key himself (queue entry). Then his go to dispatch. Its PR changes a workflow file: the planner's read and Ben's word.
5. **#853** (low): the no-go trial ended 2026-12-12, so it needs Ben's go. **#851** (medium, venv full): after the daily run is green.
6. **#788, then #789** (both medium; they merge together), under Ben's go on #412 (issuecomment-7258793227). It was given before the reset: tell Ben before the first dispatch under it. Then **#790** (a workflow file: the planner's read). Until #826 is built, check that a migration sorts after the newest on `main` before its PR merges.
7. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#524** waits for Ben's go. **#682** merges outside 2026-12-03 to 2027-01-07.
8. **#473 brief 4:** cannot run as written, since the raw captures are gone. Wait for the planner's re-scope. Its pushed commits are in draft PR #827.
9. **Cleanups, low:** #655 and #237. Their worktrees went with the old disk; the remote branches were not re-checked. One read-only pass, then one list to Ben; deletes only on his word.

### Waiting

- **On Ben, in the queue** (four Actions, no Decision; all carry the planner's Session `9fbf9480-d483-4a50-a752-4fea19aa52e4`. The planner is being cleared too: its new session sends its id, and the entries are then re-keyed):
  - "Put the new site-fee wording into the bylaws Google Doc" (#429)
  - "Send the baseball Fantrax key form" (#429; waits for the partner to pause a job)
  - "Store the football Fantrax key when it arrives" (#849)
  - "Sign the collaboration agreement with the partner" (#673)
- **On Ben, in chat:** nothing. Two local edits were offered for a commit and not answered; do not press, do them on his word: `.claude/dispatch.json` (below), and two lines on VS Code in his private `preferences.md`, which Claude wrote on his word.
- **Ben's uncommitted edit:** `.claude/dispatch.json` in the main checkout (the `claude` line and the two setup lists). On his word, copy it unchanged to a branch and a PR.

### In flight

- Builders: none.
- Open PRs: #852 (draft, planner state); #827 (draft, #473, parked); #595 (#589, parked); #563 (#556, Power BI backlog).

### The ground, read 2026-12-20

- `main` is at `cc43ec2` (PR #847), with `tests` and `pii-scan` green, and the main checkout is level with it. The role files are now `dff-planner` and `dff-builder-manager`.
- `etl-daily` is red: the last run, 50507537554 (2026-12-19), holds `nflverse` (#848) and `fantrax_core` (#849). `team_manifest` passed; `rookie` last published on 2026-12-18.
- The main checkout's `.venv`: Python 3.15.3, `pip check` clean. The pre-commit hook is installed.
- The owner's list of projects for the dispatch script names this repository.
- `supabase-dynasty` (read-only) is signed in since this session's start: its tools are loaded here. The advisor check after a schema merge can run.
- The bot has no environment on this PC until Ben's `discord_bot` secrets are back (the planner's note; not checked here).

### Peers

dff-planner (`9fbf9480-d483-4a50-a752-4fea19aa52e4` until its clear), tools-builder-manager, tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- The next scheduled `etl-daily` run: the `nflverse` Chain, counts on #848 (Next, 1).
- After #849 merges: the next scheduled run's `fantrax_core` Chain, counts on #849.
- Carried from 2026-11-29, not re-checked: #784's read of two scheduled runs in a row (the ticket is closed); the Saturday load of Ben's export, counts on #770.
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Before a local full test run: ask tools-builder-manager for the machine line.

### Decided since the last merged state PR

- 2026-12-20: #848 rewrites the published player file once, by the one-time script on the ticket (Ben, #848 issuecomment-7888697131).
- 2026-12-20: PR #856 merged on Ben's word at `205fa66`, as `916f4f8`.
- 2026-12-20: PR #847, the role rename, merged by the planner on Ben's word, as `cc43ec2`.
- 2026-12-20: PR #854 merged (`b640c12`), closing #850.
- 2026-12-20: Ben marked the old Fantrax sign-in secrets as deleted (#760 issuecomment-7888763634); not checked by an agent, which may not read the secrets list.
- 2026-12-20: the queue file is rebuilt. #429, #673 and #760 were each read first.
- 2026-12-20: #520's counts are posted (issuecomment-7889553378): `04m --live` wrote period 11, then 12.
- 2026-12-20: Ben sent the football and basketball key requests and the transaction-history request (#429 issuecomment-7889443916, issuecomment-7889182450).
