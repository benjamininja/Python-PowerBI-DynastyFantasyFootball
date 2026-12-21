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

**Saved:** 2026-12-21, session `f30fe423-e46f-45e0-95f9-6630735b9bd6`, prepared for a clear, after PRs #863, #870 and #866 merged. Compacts since the last clear: 1. The clear is due: tools PRs #381, #377 and #394 changed session-dispatch, the owner-queue mod, session-rules and the pr-code-reviewer role file. After the clear Ben invokes `session-dispatch` again before any dispatch or merge. No builder is running, no background task, the queue is empty.

### Next (in order)

1. **#848** (medium): the fix held in run 50648148257 (`01e` passed), but the `nflverse` Chain is still held: `02j_minor_eligibility` needs `04p_league_info`, which fails without the Fantrax key (#849). Posted at issuecomment-7912269697; the planner is asking Ben whether `02j` should hold the whole Chain, and records the answer on #848. Act on that answer. Otherwise read the first scheduled run after #849 merges, post counts, close.
2. **The dispatch config** (#655): PR #861 merged on Ben's word at `5e37971`, as `dd08000`; the main checkout is restored and pulled (#655 issuecomment-7913198474). The first dispatch under the light setup is its live test. Claude's PR worktree `.claude/worktrees/dispatch-light` is left: the git guard hook refused its removal (it found no local branch to match its merged PR). The same holds for `.claude/worktrees/trial-again` (PR #862's, merged). Ask Ben once whether to remove both by hand. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
3. **#859** (low, profile none, light): four small gaps from PR #856's review. Its `Blocked by: #848 closes first.` line still stands, so it is held and takes no trial dispatch; only the planner can lift that line. Then a trial dispatch (low, to 2027-01-18) or Ben's go.
4. **#849** (medium): PR #866 merged on Ben's word at `3e487ea`, as `dd52b39`; `b849-fxkey` stopped and closed out. Next: read the first scheduled `etl-daily` run after `dd52b39` for `fantrax_core` and `nflverse`; counts on #849 and #848. Review F3 (a by-hand run does not read the key from `.env`) is a line on #859 (issuecomment-7917581589).
5. **#853** done: PR #863 merged on Ben's word at `eadd175`, as `5ac464d`; review had no blocking finding, one advisory (PR #863 issuecomment-7915430984); `b853-credits` stopped and closed out. Read CI on `5ac464d` (tests and the Pages deploy were running at the merge). **#851** (medium, venv full): after the daily run is green.
6. **#788, then #789** (both medium; they merge together), under Ben's go on #412 (issuecomment-7258793227). It was given before the reset: tell Ben before the first dispatch under it. Then **#790** (a workflow file: the planner's read). Until #826 is built, check that a migration sorts after the newest on `main` before its PR merges.
6b. **GM Desk order** (#791, Ben's word in the planner's grill, 2026-12-21): #682 first once its hold lifts on 2027-01-07, then #788, then #867, #868, #869 (all medium; none dispatched before 2027-01-07). PR #870 (the name GM Desk) merged on Ben's word at `9386c4d`, as `d3d8b04`.
7. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#524** waits for Ben's go. **#682** merges outside 2026-12-03 to 2027-01-07.
8. **#473 brief 4:** cannot run as written, since the raw captures are gone. Wait for the planner's re-scope. Its pushed commits are in draft PR #827.
9. **Cleanups, low:** done 2026-12-21, recorded on #237 (issuecomment-7913197823). Eight remote branches deleted, six already gone. #237 is standing and stays open; #655 stays open for the first light dispatch.

### Waiting

- **On Ben, in the queue:** nothing. Queue Options lines go one key per semicolon (`(a) ...; (b) ...`): the pane drew no buttons for the #849 entry.
- **On Ben, in chat:** nothing. Carried: two lines on VS Code in his private `preferences.md` were offered for a commit and not answered; do not press. The worktrees `dispatch-light` and `trial-again` (Claude's merged PRs #861, #862) are left: the git guard hook refused their removal.
- **On the planner:** nothing (it ruled on #853 and read #849's Decision).

### In flight

- Builders: none.
- Open PRs: #865 (draft, planner, CONTRIBUTORS.md, #673); #852 (draft, planner state); #827 (draft, #473, parked); #595 (#589, parked); #563 (#556, Power BI backlog).
- Background tasks: none.

### The ground, read 2026-12-21

- `main` is at `bc3e95c` (PR #862), with `tests` and `pii-scan` green at `dd08000`; the main checkout is level with it. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is red: the last run, 50507537554 (2026-12-19), holds `nflverse` (#848) and `fantrax_core` (#849). `team_manifest` passed; `rookie` last published on 2026-12-18.
- The main checkout's `.venv`: Python 3.15.3, `pip check` clean. The pre-commit hook is installed.
- The owner's list of projects for the dispatch script names this repository.
- `supabase-dynasty` (read-only) is signed in since this session's start: its tools are loaded here. The advisor check after a schema merge can run.
- The bot has no environment on this PC until Ben's `discord_bot` secrets are back (the planner's note; not checked here).

### Peers

dff-planner (`ebb61d2c-269d-4690-a851-005ed04cb93f`, after its clear), tools-builder-manager (queue id `4535648e-21c4-4a75-8298-157876eba5e8`; no reproof run there until its Python 3.15 fix merges), tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- `etl-daily` run 50648148257 (2026-12-20, at `cc43ec2`) read: `team_manifest` pass; `fantrax_core` and `nflverse` held by `04p_league_info` (API key). The next run: same expected until #849.
- After #849 merges: the next scheduled run's `fantrax_core` Chain, counts on #849.
- Carried from 2026-11-29, not re-checked: #784's read of two scheduled runs in a row (the ticket is closed); the Saturday load of Ben's export, counts on #770.
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Worktree count, 2026-12-21: merged and still there 2; no commit of its own 0; unknown 0; open PR 2; locked 2; no readable HEAD 0; refused for another reason 1; outside the folder 0.
- Before a local full test run: ask tools-builder-manager for the machine line.

### Decided since the last merged state PR

- 2026-12-21: PR #866 merged on Ben's word (by button) at `3e487ea`, as `dd52b39` (#849); the planner's F1 breach fixed first. #791 closed on the planner's done read; the repo description is Ben's by hand.
- 2026-12-21: PR #870 merged on Ben's word (by button) at `9386c4d`, as `d3d8b04` (#791). PR #866 (#849) green at `1caa128`, reviewed (no blocking, three advisories, issuecomment-7917161541); waits for the planner's read and its ruling on F1, then Ben's word.
- 2026-12-21: #849 guard tests become an allowlist, Ben's option (a) by button (#849 issuecomment-7916827970).
- 2026-12-21: PR #863 merged on Ben's word (by button) at `eadd175`, as `5ac464d` (#853).
- 2026-12-21: PR #862 merged on Ben's word at `9187c5b`, as `bc3e95c`: the go-word trial runs again to 2027-01-18 (#746 issuecomment-7913540208). #859 does not qualify (blocked by #848).
- 2026-12-21: #849's guard-test question queued for Ben as a Decision; #853's file list sent to the planner.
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
