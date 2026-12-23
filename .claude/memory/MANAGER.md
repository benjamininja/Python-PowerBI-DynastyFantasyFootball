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

**Saved:** 2026-12-23, session `b9d8b3f8-6ec3-4b40-96e1-af18985df475`, at work, not prepared for a clear. No compact since the last clear. Current block: 87 lines, 10901 bytes. Read list: about 200,600 bytes (item 9). To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep. After a clear Ben types `session-dispatch` again before any dispatch, merge, resume or closeout.

### Next (in order)

1. **Merge PR #881 and then PR #882, as soon as Ben has typed `session-dispatch`.** His word for both is given (by button, PR #881 issuecomment-7994073557). Read `main`'s last run and each PR's Green again just before its merge.
   - **PR #881** (#604, low) at `4987eb5`: Green, reviewed with no finding. After it: close out `b604-bot-offline` (Ben's word is in the same comment).
   - **PR #882** (Refs #851) at `5fce308`: Green (PR #882 issuecomment-7994045183). After it: the main checkout holds the same edit uncommitted, so restore that one file there and pull at once. Then remove its worktree `m851-setupfull` and branch (this role's own).
2. **#823** (medium): **PR #880**, `b823-digest` is in its one answer round on two blocking findings, F1 and F2 (PR #880 issuecomment-7993539799). At `27ec40c` `tests` FAILED; the builder still had uncommitted edits, so a new head is coming. It has not answered yet. It also adds two texts and corrects the PR body, as the planner's read asks: no breach, and no second read if only these and the fixes change (PR #880 issuecomment-7993686329). Then: a fresh reviewer re-checks F1 and F2 only, the manager rules, Green at the new head, Ben's merge word by button, naming the ADR-0015 line. Then **#876** (medium, needs Ben's go): both edit `scripts/run_pipeline.py`, one at a time.
3. **#851:** PR #874 is merged as `026f4a1`, and `main` is green there (PR #874 issuecomment-7993866366). Read the first scheduled `etl-daily` run on 3.15, post it on #851, close.
4. **#878** (low; tier and order set by the planner): dispatch after PR #881 merges, before #682. It qualifies for the go-word trial if it is not held.
5. **The bot host's** Python and lock stay parked with #875 (owner-led); the token check of its first start is there too.
6. **#682** (medium, needs Ben's go) comes first of the app's pages: its body was checked against `main` by the planner on 2026-12-23. It waits for PR #881 and #878; the merge waits for 2027-01-07. Ben gave the go for an early build once both are merged (by button, #682 issuecomment-7994075137): dispatch it then, with no second question. **#788 and #789 are held** until #682 has merged and the planner has checked #788 again (#788's body). Then **#790** (a workflow file: the planner's read), and #867, #868, #869 (none before 2027-01-07). Until #826 is built, check that a migration sorts after the newest on `main` before its PR merges.
7. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#524** waits for Ben's go.
8. **#879** (medium, new from the planner, found at #429) needs Ben's go. **#473 brief 4** waits for the planner's re-scope: the raw captures are gone. Its pushed commits are in draft PR #827.
9. **The read list is over its budget** (tools #390): `RESUME.md` is 149,131 bytes of history from October, `GOAL-RUN.md` about 32,000 against 20,000. Read only the head of `RESUME.md` at a start. **#633** (low, its waits #629 and #630 are closed) already removes `RESUME.md`, so no new question to Ben. It edits `CLAUDE.md`: it goes after PR #881 and #878. The role file and `GOAL-RUN.md` name `RESUME.md` too, and a builder writes nothing under `.claude/`: the planner is asked to restate it first (message of 2026-12-23), with line 21 of `project-fantasy-football.md`, which still calls the bot live. Trim `GOAL-RUN.md` in a PR of its own.

### Waiting

- **On Ben:** to type `session-dispatch` (item 1). The queue file has no entry.
- **On the planner:** the restatement of #633 (item 9).
- Two lines on VS Code in Ben's private `preferences.md` were offered for a commit and not answered; do not press.

### In flight

- Builder: `b823-digest` (#823, PR #880, session `8dc88972-797f-4a36-a706-f5c439407d7e`), busy in the round. Its closeout after the merge has Ben's word (PR #881 issuecomment-7994073557).
- Builder: `b604-bot-offline` (#604, PR #881, session `2df93cd7-1ba5-43eb-b00f-90c5321ce7d9`), done, waits for the merge. Dispatched by session `6c3544fe`.
- Open PRs: #880 (item 2); #881 and #882 (item 1, word given); #865 (draft, planner, #673); #852 (draft, planner state); #827 (draft, #473, parked); #595 (#589, parked); #563 (#556, Power BI backlog).
- Background tasks: none.

### The ground, read 2026-12-23

- `main` is at `026f4a1`; the main checkout is level with it, but for Ben's uncommitted `.claude/dispatch.json` (item 1). The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green on 2026-12-21 and 2026-12-22, all three Chains. From `026f4a1` the workflows run on Python 3.15 and install from the lock. `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (#848).
- The main checkout's `.venv` is Python 3.15.3. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), tools-builder-manager (`bbb4cd57-0808-4f9a-9ad2-95ff97172033`), tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- The first scheduled `etl-daily` run at or after `026f4a1` (#851).
- The no-go dispatches of the second trial, for the planner's count on #746 by 2027-01-18: #859, merged with no finding, nothing wrong; #604, PR #881, no finding.
- The Saturday load of Ben's export, counts on #770 (carried, not re-checked).
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- count of worktrees, 2026-12-23, at this save: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 3; no readable HEAD 0; refused for another reason 1; outside the folder 0. Loose branches: every bucket 0.
- Before a local full test run: ask tools-builder-manager for the machine line.

### Decided since the last merged state PR

- 2026-12-23: PR #881 and PR #882 may merge at `4987eb5` and `5fce308`; `b604-bot-offline` and `b823-digest` may be closed out, each after its own merge (Ben, by button, PR #881 issuecomment-7994073557).
- 2026-12-23: #682 may be built early, after PR #881 and #878; its merge still waits for 2027-01-07 (Ben, by button, #682 issuecomment-7994075137).
- 2026-12-23: Ben changed `setupFull` in `.claude/dispatch.json` by hand and said it is saved; PR #882 carries it.
- 2026-12-23: PR #874 merged at `6d7e9ee` on Ben's word, as `026f4a1`, and `b851-py315` closed out; #604 dispatched with no go, the second trial's second (#746).
- 2026-12-23: `b851-py315` may be closed out after the merge, confirmed in the closing session (Ben, by button, PR #874 issuecomment-7993540475).
- 2026-12-23: PR #874 may merge at `6d7e9ee` (Ben, by button, PR #874 issuecomment-7993312041).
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
