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

**Saved:** 2026-12-23, about 06:30 Central, session `4cd1d094-eeba-4a51-a1c1-b0541d6ab55d`, prepared for a clear. No compact since the last clear. Current block: 74 lines, about 8,800 bytes. Read list: about 200,200 bytes (item 9). The clear takes in tools PR #397 (session-rules: a clear by default, prep at about 200K, budgets). After it Ben types `session-dispatch` again before any merge, resume or closeout.

### Next (in order)

1. **PR #873** (#859, low): **Green at `860d0f5`, reviewed, no finding** (PR #873 issuecomment-7992242399). Ask Ben for the merge word by button, at that head: it changes `docs/data_model.yml` (a header comment) and `scripts/check_data_model.py`. After the merge: pull the main checkout, read CI on `main`, close out `b859-gaps`, then post on #655 that the light setup held (its first dispatch; the builder's tests and checks ran in it) and ask the planner whether #655 closes.
2. **PR #874** (#851, medium): draft at `b71fa65`; `storage-pg` was still running at this save, every other check was SUCCESS on Linux with 3.15. The builder takes it out of draft and messages when green. Then the code review at `high`, one pass, `mrp-dff-code-review` (a workflow file that names a `SUPABASE_*` secret changes, so the supabase-auditor's file is a further ruleset); the planner's read (workflow files, `CLAUDE.md`); Ben's word. It may conflict with PR #873 in `notebooks/etl_helpers.py`: then it takes a merge of `main`. After the merge: read one scheduled `etl-daily` run on 3.15, post it on #851, close.
3. **After PR #874 merges, for Ben:** `setupFull` in `.claude/dispatch.json` installs `requirements.txt`; it should install `requirements.lock`. Ben's own edit: give him the exact line. The bot host's Python and lock are parked too (#851 issuecomment-7991978716).
4. **One message to the planner,** with the read request for PR #874: `etl_helpers.py` lines 798, 806 and 1049 hold the same `inplace` keyword (a follow-up); `nflreadpy` is held below 0.2, so 0.2 needs a ticket; two loose merged branches are left for the sweep.
5. **#788, then #789** (both medium; they merge together), under Ben's go on #412 (issuecomment-7258793227), given before the reset: tell Ben before the first dispatch under it. Then **#790** (a workflow file: the planner's read). Until #826 is built, check that a migration sorts after the newest on `main` before its PR merges.
6. **GM Desk order** (#791, Ben's word, 2026-12-21): #682 first once its hold lifts on 2027-01-07, then #788, then #867, #868, #869 (all medium; none before 2027-01-07).
7. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#524** waits for Ben's go.
8. **#473 brief 4** waits for the planner's re-scope: the raw captures are gone. Its pushed commits are in draft PR #827.
9. **The read list is over its budget** (tools #390): `RESUME.md` is 149,131 bytes of history from October, `GOAL-RUN.md` 31,923 against 20,000. Read only the head of `RESUME.md` at a start. Proposal for Ben, by button: cut `RESUME.md` to a pointer (git keeps the history), and trim `GOAL-RUN.md` in a PR of its own.

### Waiting

- **On Ben, in the queue:** nothing. The queue file has no entry.
- **On Ben, in chat:** the merge word for PR #873 (not asked yet). Two lines on VS Code in his private `preferences.md` were offered for a commit and not answered; do not press.
- **On the planner:** nothing yet (item 4).

### In flight

- Builders: `b851-py315` (#851, session `13847c51-76f7-4599-aa28-5e05a169d32a`, working); `b859-gaps` (#859, session `c1994ccc-1608-4db6-8224-99fbec0f23f5`, branch `fix/859-registry-int32-gaps`, finished, not closed out). Both were dispatched by session `4cd1d094`; a later session closes them out only on Ben's direct word, per builder (`GOAL-RUN.md`): ask with the merge question.
- Open PRs: #873 and #874 (above); #865 (draft, planner, #673); #852 (draft, planner state); #827 (draft, #473, parked); #595 (#589, parked); #563 (#556, Power BI backlog).
- Background tasks: none.

### The ground, read 2026-12-23

- `main` is at `d88cf2f` (data PR #872), CI green; the main checkout is two data commits behind it. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green on 2026-12-21 and 2026-12-22, all three Chains. Until PR #874 merges, a run can pick up `nflreadpy` 0.2.0, which no run has used: look there first if one fails (#851 issuecomment-7991833338). `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (#848).
- The main checkout's `.venv` is Python 3.15.3. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
- The bot has no environment on this PC until Ben's `discord_bot` secrets are back (the planner's note; not checked).

### Peers

dff-planner (`5f160504-1582-4091-b39a-57144bcedb4f`), tools-builder-manager (`89da42e4-cbad-40b2-a04b-4be66d9073d5`), tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- The first scheduled `etl-daily` run after PR #874 merges (#851).
- The no-go dispatches of the second trial, for the planner's count on #746 by 2027-01-18: #859, nothing wrong so far.
- The Saturday load of Ben's export, counts on #770 (carried, not re-checked).
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- count of worktrees, 2026-12-23: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 2; no readable HEAD 0; refused for another reason 1; outside the folder 0. Loose branches: merged 2, every other bucket 0.
- Before a local full test run: ask tools-builder-manager for the machine line.

### Decided since the last merged state PR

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
