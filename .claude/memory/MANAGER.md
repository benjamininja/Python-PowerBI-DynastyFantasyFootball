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
- **The bot** is in planned downtime (#875): it is not restarted after a
  clear.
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

**Saved:** 2026-12-23, session `ac238f86-a03d-427c-a81f-4a3aa460e561`, at its start after the clear; no compact since. Current block: 62 lines, 8426 bytes. Read list: about 200,600 bytes, not re-measured (item 12). To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep. After a clear Ben types `session-dispatch` again before any dispatch, merge, resume or closeout.

### Next (in order)

1. **Ben typed `session-dispatch` in this session** (2026-12-23, 15:46 UTC); a clear ends it. A message to a builder from the new session, and its closeout, need Ben's direct word again.
2. **PR #888** (#876, medium) at `59653ef`: Green on one read, F1 and F2 closed (PR #888 issuecomment-7998572703). **Next: the planner's read of `3f1c3f7..59653ef`**, which it does first after its own clear, posted on the PR: does the one-sentence ADR-0008 amendment stay, and does the digest of a raising run fit #876. With no breach, read Green and `main` again, post the Green note and merge. **Ben's word is given (PR #888 issuecomment-7998989934):** merge at `59653ef` and close out `b876-notify` once the planner posts no breach and the checks read green; a breach or a new head goes back to him. After its closeout run the branch sweep: its dry run names `worktree-b876-notify` and `worktree-b568-snapshot`.
3. **`main` at `c325b9d`** (PR #896's merge): read its checks before any merge; red means a revert PR and an Action for Ben. `385f7ca` was green. The first Daily Run after `385f7ca` files about 28 new `minor_contract` findings (99 to 126), as expected.
4. **#682's PR #887** at `2f7faa9`: reviewed twice, no blocking, five advisory (PR #887 issuecomment-7996060247); insert or update by key stands. F1 (two unnamed players) and F5 (the retry has no test) are advised before owners use the page. It goes to the app manager once that session runs; until then it is held here. Merge from 2027-01-08 (ADR-0026), on Ben's word, after `export_static.py --out _site` and the security review at the merging head.
5. **Lanes** (#884): the order of all work and each lane's first list are in #884 issuecomment-7998651855. The planner starts the etl and app managers after its own clear and says when they run. PR #888 stays here to its end. This manager keeps `lane:general` and `lane:docs`; it starts no `lane:etl` or `lane:app` ticket while those starts are imminent. The merged worktree `p884-lanes` is the planner's own to clean.
6. **Small follow-ups for the planner:** the project memory still names DLF as a `03x` input (F1 of PR #893, issuecomment-7997049812). #568's allow rule for Ben's settings file is on #568 issuecomment-7996478874: Ben's own edit, not asked yet. The branch sweep waits: its dry run names `worktree-b876-notify`, whose builder is running.
7. **#851:** read the first scheduled `etl-daily` run on 3.15 (none had started by 15:44 UTC on 2026-12-23), post it on #851, close.
8. **The bot host's** Python and lock stay parked with #875 (owner-led); the token check of its first start is there too.
9. **Migrations:** until #826 is built, check that a migration sorts after the newest on `main` before its PR merges. #788, #789, #790, #867, #868 and #869 are the other lanes' (item 5).
10. **#522, #523** wait for the planner's restatement (no `Profile:` or `venv:` line); #523 also waits for #521. **#473 brief 4** waits for the planner's re-scope: the raw captures are gone. Its pushed commits are in draft PR #827.
11. **State PRs:** PR #896 merged. GitHub deletes this branch at each such merge, so take `main` in and push it again right after. The next one is at a later check-in with Ben. `scripts/run_pipeline.py` has one builder at a time: after PR #888 comes #413, then #879 (#413 issuecomment-7998652743). #93 brief 4 waits until February with #875.
12. **The read list is over its budget** (tools #390): `RESUME.md` is 149,131 bytes of history from October, `GOAL-RUN.md` about 32,000 against 20,000. Read only the head of `RESUME.md` at a start. **#633**, which removes it, is answered and held only until PR #887 merges. The planner's own PR takes `RESUME.md` and the #164 and #166 resolutions off the start read list (#884 issuecomment-7998652745).

### Waiting

- **On Ben:** nothing. The queue file has no entry.
- **On the planner:** the read of PR #888's last change (item 2); Ben's word already stands on it.
- **On a builder:** nothing.
- Two lines on VS Code in Ben's private `preferences.md` were offered for a commit and not answered; do not press.

### In flight

- Builders, both dispatched by earlier sessions on 2026-12-23; a message or a closeout from another session needs Ben's direct word.
  - `b876-notify` (#876, medium), session `8d37fa3b-a4c3-4d73-a000-a009ac12bbfb`, base `435ad2f`; it has reported Green and waits.
  - `b682-choices` (#682, medium), session `d4165d17-4594-4017-97ce-ebf3d92a1e7a`, base `bcd8569`.
- Open PRs: #888 (`59653ef`, item 2); #887 (`2f7faa9`, item 4); #865 (draft, planner, #673); #827 (draft, #473, parked); #563 (#556, Power BI backlog).
- Background tasks: none.

### The ground, read 2026-12-23

- `main` is at `c325b9d` (item 3); the main checkout is level with it and clean. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green on 2026-12-21 and 2026-12-22, all three Chains. From `026f4a1` the workflows run on Python 3.15 and install from the lock. `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (#848).
- The main checkout's `.venv` is Python 3.15.3. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), tools-builder-manager (`28056c53-3643-4be2-8673-5809a4bad9ae`), tools-owner-queue-manager (`db1990f3-e59e-4b90-bdef-d5f634443d29`), tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- The first scheduled `etl-daily` run at or after `026f4a1` (#851), and the first at or after `6e69f87`: its `keepalive` job reads success in `gh run view <id> --json jobs`, posted on #93. A refusal of `GITHUB_TOKEN` parks. A red `keepalive` alone turns the run red though the data landed.
- The no-go dispatches of the second trial, for the planner's count on #746 by 2027-01-18: #859, merged with no finding, nothing wrong; #604, PR #881, merged with no finding, nothing wrong; #878, PR #883, merged with two advisories, nothing wrong; #408, PR #892, merged with no finding, nothing wrong; #589 (PR #893), #637 (PR #891) and #568 (PR #894), merged with no blocking finding, nothing wrong.
- The Saturday load of Ben's export, counts on #770 (carried, not re-checked).
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- count of worktrees, 2026-12-23: merged and still there 1; no commit of its own 0; unknown 0; open PR 2; locked 1; no readable HEAD 0; refused for another reason 2; outside the folder 0. count of loose branches: merged 2, the rest 0 (before PR #896).
- The session-dispatch plugin's 0.9.0 (benjamininja/skills-plugins-hooks-agents#406) warns a role session at 215,000 and 250,000 tokens; builders started after its pull load it, the six running ones do not (told by tools-builder-manager, not checked).
- A script that imports a notebook module runs from the worktree it tests: the bootstrap puts the current folder's `notebooks/` first, so from the main checkout it loads the wrong modules.
- Before a local full test run: ask tools-builder-manager for the machine line.
- While a reviewer runs, the manager stays in its folder: moving into a worktree refuses the reviewers' shell (PR #889 issuecomment-7996059441).

### Decided since the last merged state PR

- 2026-12-23: PR #888 may merge at `59653ef`, and `b876-notify` may be closed out, once the planner reads no breach (Ben, by button, PR #888 issuecomment-7998989934).
- 2026-12-23: PR #896 merged at `fc2700d` on Ben's word, as `c325b9d` (PR #896 issuecomment-7998990675).
- 2026-12-23: the merged worktree of `docs/lanes-goal-run` removed on Ben's word (PR #890 issuecomment-7998991362).
