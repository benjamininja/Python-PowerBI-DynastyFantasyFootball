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

**Saved:** 2026-12-23, session `4cd1d094-eeba-4a51-a1c1-b0541d6ab55d`, started after the clear. Compacts since the last clear: 0. Ben invoked `session-dispatch` in this session on 2026-12-23. The next boundary is a clear: tools PR #397 changed session-rules. The queue is empty.

### Next (in order)

1. **#851** (medium, venv full): draft PR #874. Ben chose uv, run by the manager; the three lock files are made and with the builder (issuecomment-7992138657). Next: PR green, the code review at high, the planner's read (workflow files), then Ben's word. After the merge, read one scheduled `etl-daily` run on 3.15 before the ticket closes. Parked for Ben: `setupFull` in `.claude/dispatch.json` installs the loose list; the bot host's Python and lock.
2. **The dispatch config** (#655): merged as `dd08000`. The first dispatch under the light setup is its live test. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
3. **#859** (low, light): PR #873 green at `860d0f5`; the code review (low, with the supabase-auditor's rules) is running. Next: post the review and the re-proof, then Ben's word. Then post on #655 how the light setup went.
6. **#788, then #789** (both medium; they merge together), under Ben's go on #412 (issuecomment-7258793227). It was given before the reset: tell Ben before the first dispatch under it. Then **#790** (a workflow file: the planner's read). Until #826 is built, check that a migration sorts after the newest on `main` before its PR merges.
6b. **GM Desk order** (#791, Ben's word in the planner's grill, 2026-12-21): #682 first once its hold lifts on 2027-01-07, then #788, then #867, #868, #869 (all medium; none dispatched before 2027-01-07). PR #870 (the name GM Desk) merged on Ben's word at `9386c4d`, as `d3d8b04`.
7. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#524** waits for Ben's go. **#682** merges outside 2026-12-03 to 2027-01-07.
8. **#473 brief 4:** cannot run as written, since the raw captures are gone. Wait for the planner's re-scope. Its pushed commits are in draft PR #827.
9. **Cleanups, low:** done 2026-12-21, recorded on #237 (issuecomment-7913197823). Eight remote branches deleted, six already gone. #237 is standing and stays open; #655 stays open for the first light dispatch.

### Waiting

- **On Ben, in the queue:** nothing. Queue Options lines go one key per semicolon (`(a) ...; (b) ...`): the pane drew no buttons for the #849 entry.
- **On Ben, in chat:** nothing. Carried: two lines on VS Code in his private `preferences.md` were offered for a commit and not answered; do not press. The worktrees `dispatch-light` and `trial-again` are gone (read 2026-12-23); the local branch `docs/746-trial-again` (PR #862, merged) is left.
- **On the planner:** nothing yet. To send with the next message: `etl_helpers.py` lines 798, 806 and 1049 (`inplace`); `tests/test_fantrax_player_ids.py` fails on a PC whose `.env` holds the key, once PR #873 merges; `nflreadpy` 0.2 needs its own ticket.

### In flight

- Builders: `b851-py315` (#851, session `13847c51-76f7-4599-aa28-5e05a169d32a`); `b859-gaps` (#859, session `c1994ccc-1608-4db6-8224-99fbec0f23f5`). Both from `d88cf2f`; both edit `notebooks/etl_helpers.py`, in different places.
- Open PRs: #873 (#859) at `860d0f5`, in review; #874 (#851, draft); #865 (draft, planner, CONTRIBUTORS.md, #673); #852 (draft, planner state); #827 (draft, #473, parked); #595 (#589, parked); #563 (#556, Power BI backlog).
- Background tasks: the code review of PR #873 at `860d0f5`; it returns findings to this session.

### The ground, read 2026-12-23

- `main` is at `d88cf2f` (data PR #872), with `tests`, `pii-scan` and the Pages deploy green; the main checkout is two data commits behind it. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green: runs 50889052914 (2026-12-21) and 51129580031 (2026-12-22) published `fantrax_core`, `nflverse` and `team_manifest`. `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (undecided, #848).
- The main checkout's `.venv`: Python 3.15.3, `pip check` clean. The pre-commit hook is installed.
- The owner's list of projects for the dispatch script names this repository.
- `supabase-dynasty` (read-only) is signed in since this session's start: its tools are loaded here. The advisor check after a schema merge can run.
- The bot has no environment on this PC until Ben's `discord_bot` secrets are back (the planner's note; not checked here).

### Peers

dff-planner (`5f160504-1582-4091-b39a-57144bcedb4f`, after its clear), tools-builder-manager (queue id `89da42e4-cbad-40b2-a04b-4be66d9073d5`; no reproof run there until its Python 3.15 fix merges), tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- Carried from 2026-11-29, not re-checked: #784's read of two scheduled runs in a row (the ticket is closed); the Saturday load of Ben's export, counts on #770.
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Worktree count, 2026-12-23: three beside the main checkout (`p673-contributors`, `state-manager`, `state-planner`).
- Before a local full test run: ask tools-builder-manager for the machine line.

### Decided since the last merged state PR

- 2026-12-23: #851's lock tool is uv, the manager runs it (Ben, by button, #851 issuecomment-7992138657).
- 2026-12-23: #851 dispatched on Ben's go, medium. #859 dispatched with no go, low: the second trial's first no-go dispatch (#746).
- 2026-12-23: #849 and #848 closed on Ben's word, counts posted (#849 issuecomment-7991470497, #848 issuecomment-7991472116).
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
