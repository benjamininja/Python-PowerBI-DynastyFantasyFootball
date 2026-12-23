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

**Saved:** 2026-12-23, session `99f57a5e-2779-4e68-8409-eac43d7ef75e`, prepared for a clear. No compact since the last clear. Current block: 85 lines, 10253 bytes. Read list: about 200,600 bytes (item 9). To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep. After a clear Ben types `session-dispatch` again before any dispatch, merge, resume or closeout.

### Next (in order)

1. **PR #874** (#851, medium), draft, every check green at `6d7e9ee`, no conflict, 612 lines.
   - **The code review is done:** two passes, nothing blocking, five advisories; the review and the Green note are on PR #874. Four advisories are in #878 (`Tier: unset`, the planner's to set); the fifth is #875's.
   - The planner needs no third read: the last commit holds only the `01a` line and the two workflow comments (PR #874 issuecomment-7992646611; the diff from `4beff85` was read).
   - **Ben's merge word and his word for the closeout of `b851-py315` are given** at `6d7e9ee` (PR #874 issuecomment-7993312041). **Not merged:** it is still a draft, and `gh pr ready 874` is Ben's own hand (the builder's call was refused; no session runs it for the builder).
   - Once it is ready: read the head, Green and `main`'s last finished runs again, merge squash with `--match-head-commit`, pull, read `main`'s CI, record it on the PR. A moved head needs a new word. The closeout word was given in session `99f57a5e`; `GOAL-RUN.md` asks for it in the closing session, so confirm it by button first.
   - After the merge: read one scheduled `etl-daily` run on 3.15, post it on #851, close.
2. **#823** (medium): `b823-digest` is building. Its plan is on the ticket (2026-12-23): no new column; missed Tuesdays and a raise after `finish` are closed. Ask the planner to read the PR: F1 is closed only once a `daily` run exists again, and a kill between `finish` and the post stays silent, against a ticket that says all three close. Its PR keeps Ben's merge word. Then **#876** (medium, needs Ben's go): both edit `scripts/run_pipeline.py`, one at a time.
3. **CI on `main` at `207ec3a`** (PR #873) is SUCCESS: `tests`, `migrate`, `pii-scan`. Read the last finished run again before the next merge.
4. **#604** (low, restated) after PR #874 merges: both touch `CLAUDE.md`. Its PR keeps Ben's merge word. It may go under the go-word trial.
5. **After PR #874 merges, for Ben:** `setupFull` in `.claude/dispatch.json` installs `requirements.txt`; it should install `requirements.lock`. Ben's own edit: give him the exact line. The bot host's Python and lock stay parked with #875 (owner-led).
6. **#682** (medium, needs Ben's go) comes first of the app's pages: its body was checked against `main` by the planner on 2026-12-23. It waits for PR #874 and #604; the merge waits for 2027-01-07. Ben's order of 2026-12-21 puts the page after that hold lifts (#682's last comment), so an early build is asked by button as a change to it; the planner advises yes. **#788 and #789 are held** until #682 has merged and the planner has checked #788 again (#788's body). Then **#790** (a workflow file: the planner's read), and #867, #868, #869 (none before 2027-01-07). Until #826 is built, check that a migration sorts after the newest on `main` before its PR merges.
7. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#524** waits for Ben's go.
8. **#878** (`Tier: unset`): the lock check and four stale texts. The planner is to be told its number. **#473 brief 4** waits for the planner's re-scope: the raw captures are gone. Its pushed commits are in draft PR #827.
9. **The read list is over its budget** (tools #390): `RESUME.md` is 149,131 bytes of history from October, `GOAL-RUN.md` about 32,000 against 20,000. Read only the head of `RESUME.md` at a start. Proposal for Ben, by button: cut `RESUME.md` to a pointer (git keeps the history; #633 is the ticket), and trim `GOAL-RUN.md` in a PR of its own.

### Waiting

- **On Ben:** `gh pr ready 874` (item 1), given to him in chat. The queue file has no entry.
- **On the planner:** nothing new. Its answers of 2026-12-23 are on the tickets: #682 and #788 (item 6), #877 (`nflreadpy` 0.2, backlog), #655 and #853 (closed).
- Two lines on VS Code in Ben's private `preferences.md` were offered for a commit and not answered; do not press.

### In flight

- Builder: `b823-digest` (#823, session `8dc88972-797f-4a36-a706-f5c439407d7e`), busy. Dispatched by session `99f57a5e`: after a clear its closeout needs Ben's direct word.
- Builder: `b851-py315` (#851, session `13847c51-76f7-4599-aa28-5e05a169d32a`), alive. It was dispatched by session `4cd1d094`: closing it out needs Ben's direct word (`GOAL-RUN.md`), not yet asked.
- Open PRs: #874 (above); #865 (draft, planner, #673); #852 (draft, planner state); #827 (draft, #473, parked); #595 (#589, parked); #563 (#556, Power BI backlog).
- Background tasks: none.

### The ground, read 2026-12-23

- `main` is at `207ec3a`; the main checkout is level with it. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green on 2026-12-21 and 2026-12-22, all three Chains. Until PR #874 merges, a run can pick up `nflreadpy` 0.2.0, which no run has used: look there first if one fails (#851 issuecomment-7991833338). `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (#848).
- The main checkout's `.venv` is Python 3.15.3. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), tools-builder-manager (`c48682b4-6981-465d-99d9-20ce89bf4095`), tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- The first scheduled `etl-daily` run after PR #874 merges (#851).
- The no-go dispatches of the second trial, for the planner's count on #746 by 2027-01-18: #859, merged with no finding, nothing wrong.
- The Saturday load of Ben's export, counts on #770 (carried, not re-checked).
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- count of worktrees, 2026-12-23, at this save: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 2; no readable HEAD 0; refused for another reason 1; outside the folder 0. Loose branches: every bucket 0.
- Before a local full test run: ask tools-builder-manager for the machine line.

### Decided since the last merged state PR

- 2026-12-23: PR #874 may merge at `6d7e9ee` and `b851-py315` be closed out (Ben, by button, PR #874 issuecomment-7993312041).
- 2026-12-23: #823 dispatched on Ben's go, by button (#823 issuecomment-7993138080); #655 and #853 closed on the planner's reads.
- 2026-12-23: the branch sweep (`closeout.py --branches --apply`) runs at each closeout with no further word (Ben, by pane; #237, the comment of this day).
- 2026-12-23: the `01a` line of #851 is Ben's own hand (by button, #851 issuecomment-7992755725); #823 may be dispatched (by button, #823 issuecomment-7992754696).
- 2026-12-23: PR #873 merged at `860d0f5` on Ben's word, as `207ec3a` (#859 closed), and `b859-gaps` closed out on his word (PR #873 issuecomment-7992550272).
- 2026-12-23: #851's lock tool is uv, the manager runs it (Ben, by button, #851 issuecomment-7992138657).
- 2026-12-23: #851 dispatched on Ben's go (#851 issuecomment-7991565123); #859 with no go, the second trial's first (#746).
- 2026-12-23: #849 and #848 closed on Ben's word (#849 issuecomment-7991470497, #848 issuecomment-7991472116).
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
