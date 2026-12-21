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

**Saved:** 2026-12-21, session `f30fe423-e46f-45e0-95f9-6630735b9bd6` (started after the 2026-12-20 clear). Compacts since the last clear: 0. Ben typed `session-dispatch` in this session on 2026-12-21.

### Next (in order)

1. **#848** (medium): the fix held in run 50648148257 (`01e` passed), but the `nflverse` Chain is still held: `02j_minor_eligibility` needs `04p_league_info`, which fails without the Fantrax key (#849). Posted at issuecomment-7912269697; the planner is asking Ben whether `02j` should hold the whole Chain, and records the answer on #848. Act on that answer. Otherwise read the first scheduled run after #849 merges, post counts, close.
2. **The dispatch config** (#655): PR #861 merged on Ben's word at `5e37971`, as `dd08000`; the main checkout is restored and pulled (#655 issuecomment-7913198474). The first dispatch under the light setup is its live test. Claude's PR worktree `.claude/worktrees/dispatch-light` is left: the git guard hook refused its removal (it found no local branch to match its merged PR). The same holds for `.claude/worktrees/trial-again` (PR #862's, merged). Ask Ben once whether to remove both by hand. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
3. **#859** (low, profile none, light): four small gaps from PR #856's review. It no longer has to wait for #848 to close (#848 now waits on #849); on Ben's go and his `session-dispatch`.
4. **#849** (medium): Ben stored the football key (#849 issuecomment-7913535229; the queue entry is removed). Dispatched 2026-12-21 on Ben's go as `b849-fxkey` (session `f5509069-8dd8-4f2d-8e51-4a2609dfb44b`, base `bc3e95c`, light). Its PR changes a workflow file: the planner's read and Ben's word. After the merge, read the next scheduled run's `fantrax_core` and `nflverse` Chains; counts on #849 and #848.
5. **#853** (low): dispatched 2026-12-21 on Ben's go as `b853-credits` (session `227d2d5a-d0c9-46cc-816c-a7bc7249353d`, base `bc3e95c`, light setup: its first live test). Its PR touches `mouserat_trade-bud/`, so it merges on Ben's word after re-proof and review. **#851** (medium, venv full): after the daily run is green.
6. **#788, then #789** (both medium; they merge together), under Ben's go on #412 (issuecomment-7258793227). It was given before the reset: tell Ben before the first dispatch under it. Then **#790** (a workflow file: the planner's read). Until #826 is built, check that a migration sorts after the newest on `main` before its PR merges.
7. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#524** waits for Ben's go. **#682** merges outside 2026-12-03 to 2027-01-07.
8. **#473 brief 4:** cannot run as written, since the raw captures are gone. Wait for the planner's re-scope. Its pushed commits are in draft PR #827.
9. **Cleanups, low:** done 2026-12-21, recorded on #237 (issuecomment-7913197823). Eight remote branches deleted, six already gone. #237 is standing and stays open; #655 stays open for the first light dispatch.

### Waiting

- **On Ben, in the queue:** nothing. The last entry, the collaboration agreement, was removed 2026-12-21 on Ben's word (#673, grill round 3): it becomes a public `CONTRIBUTORS.md` by a planner PR, with no queue entry.
- **On Ben, in chat:** nothing. Two local edits were offered for a commit and not answered; do not press, do them on his word: `.claude/dispatch.json` (below), and two lines on VS Code in his private `preferences.md`, which Claude wrote on his word.

### In flight

- Builders: `b849-fxkey` (#849), session `f5509069-8dd8-4f2d-8e51-4a2609dfb44b`, branch `worktree-b849-fxkey`; `b853-credits` (#853), session `227d2d5a-d0c9-46cc-816c-a7bc7249353d`, worktree branch `worktree-b853-credits`.
- Open PRs: #852 (draft, planner state); #827 (draft, #473, parked); #595 (#589, parked); #563 (#556, Power BI backlog).

### The ground, read 2026-12-20

- `main` is at `cc43ec2` (PR #847), with `tests` and `pii-scan` green, and the main checkout is level with it. The role files are now `dff-planner` and `dff-builder-manager`.
- `etl-daily` is red: the last run, 50507537554 (2026-12-19), holds `nflverse` (#848) and `fantrax_core` (#849). `team_manifest` passed; `rookie` last published on 2026-12-18.
- The main checkout's `.venv`: Python 3.15.3, `pip check` clean. The pre-commit hook is installed.
- The owner's list of projects for the dispatch script names this repository.
- `supabase-dynasty` (read-only) is signed in since this session's start: its tools are loaded here. The advisor check after a schema merge can run.
- The bot has no environment on this PC until Ben's `discord_bot` secrets are back (the planner's note; not checked here).

### Peers

dff-planner (`458126e1-fbda-436f-acc7-1a7858804a0d`), tools-builder-manager (queue id `4535648e-21c4-4a75-8298-157876eba5e8`; no reproof run there until its Python 3.15 fix merges), tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- `etl-daily` run 50648148257 (2026-12-20, at `cc43ec2`) read: `team_manifest` pass; `fantrax_core` and `nflverse` held by `04p_league_info` (API key). The next run: same expected until #849.
- After #849 merges: the next scheduled run's `fantrax_core` Chain, counts on #849.
- Carried from 2026-11-29, not re-checked: #784's read of two scheduled runs in a row (the ticket is closed); the Saturday load of Ben's export, counts on #770.
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Before a local full test run: ask tools-builder-manager for the machine line.

### Decided since the last merged state PR

- 2026-12-21: PR #862 merged on Ben's word at `9187c5b`, as `bc3e95c`: the go-word trial runs again to 2027-01-18 (#746 issuecomment-7913540208). #859 does not qualify (blocked by #848).
- 2026-12-21: the agreement queue entry is removed with no replacement (#673, grill rounds 1 to 3).
- 2026-12-21: the bylaws queue entry is removed; #864 (owner-led, 2027-28 bylaws) replaces it. Ben's Note recorded first, on his word (#429 issuecomment-7914563757).
- 2026-12-21: #849 dispatched on Ben's go (by button), medium.
- 2026-12-21: #853 dispatched on Ben's go (by button), low, before the trial was needed.
- 2026-12-21: PR #861 merged on Ben's word at `5e37971`, as `dd08000`.
- 2026-12-21: eight stale remote branches deleted on Ben's word (#237 issuecomment-7913197823).
- 2026-12-21: #848's fix held; the `nflverse` Chain is held by `02j`'s need on `04p` (#848 issuecomment-7912269697).
- 2026-12-20: #848 rewrites the published player file once, by the one-time script on the ticket (Ben, #848 issuecomment-7888697131).
- 2026-12-20: PR #856 merged on Ben's word at `205fa66`, as `916f4f8`.
- 2026-12-20: PR #847, the role rename, merged by the planner on Ben's word, as `cc43ec2`.
- 2026-12-20: PR #854 merged (`b640c12`), closing #850.
- 2026-12-20: Ben marked the old Fantrax sign-in secrets as deleted (#760 issuecomment-7888763634); not checked by an agent, which may not read the secrets list.
- 2026-12-20: the queue file is rebuilt. #429, #673 and #760 were each read first.
- 2026-12-20: #520's counts are posted (issuecomment-7889553378): `04m --live` wrote period 11, then 12.
- 2026-12-20: Ben sent the football and basketball key requests and the transaction-history request (#429 issuecomment-7889443916, issuecomment-7889182450).
