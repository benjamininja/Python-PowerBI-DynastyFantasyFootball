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

**Saved:** 2026-12-24, about 15:15Z, session `d22286bb-3530-4921-a902-20444a1c7dd5` (started by the planner's start line). It has not compacted since its start. `session-dispatch` is not typed in it yet, so it only reads. Current block: 69 lines, about 10200 bytes. Read list: about 202,000 bytes, of which `RESUME.md` is about 149,000 (item 11). To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep.

### Next (in order)

1. **Three leftover branches** (#237 issuecomment-8037133597): local `worktree-e558-season2` and `worktree-e900-season-tests`, and `state/dff-central-builder-manager` on GitHub. Nothing in them is lost. Ben's word to delete all three, and to run the sweep at every later closeout, merged branches on GitHub included, is on #237 (issuecomment-8037268806). They wait only for `session-dispatch`. Then: the sweep with `--apply`, the state branch by a delete of its own, the result on #237.
2. **#633 waits for the planner's ruling** (#633 issuecomment-8036817401). PR #887 has merged, so the reason on its `Held:` line is gone, but open PRs #905 and #827 change files its brief changes. The `held` label is the planner's or Ben's to remove. Once it is off and the shared files are settled, it is low and needs no go: post the lane line, then dispatch. #895 comes after it (backlog, so it needs Ben's word).
3. **F1 of PR #914** (issuecomment-8035129486): a clause for `scripts/reproof.py` in the closed list. The planner's to propose, for the next `GOAL-RUN.md` PR.
4. **Nothing else** in `lane:general` or `lane:docs` is ready, read again 2026-12-24: #895 and #620 are backlog, #814 is held, #237 is standing cleanup, the rest are owner-led. `session-dispatch` is typed by Ben again after each clear.
5. **Lanes** (#884): dff-etl-manager and dff-app-manager run since 2026-12-23. This manager takes `lane:general` and `lane:docs` only. With more than one manager, no merge goes in until the `tests` run on `main`'s newest commit is green (`GOAL-RUN.md`, "Lanes"). The order of all work: #884 issuecomment-7998651855. The merged worktree `p884-lanes` is the planner's own to clean.
6. **`CLAUDE.md` still names `--delete-branch`** in its Git rule, against the first line under Reads. It may change once the tools planner settles the wording; told to the planner, 2026-12-24.
7. **The bot host's** Python and lock stay parked with #875 (owner-led); the token check of its first start is there too.
8. **The owner's queue:** the other managers send ready entries here, each with its own id on the `Session:` line. Migrations are the etl manager's turn to give.
9. **#522, #523 and #473 brief 4** are the etl lane's now and wait for the planner (its own Next list has them; #473's pushed commits are in draft PR #827).
10. **State PRs:** PR #896 merged. GitHub deletes this branch at each such merge, so take `main` in and push it again right after. The next one is at a later check-in with Ben.
11. **The read list is over its budget** (tools #390): `RESUME.md` is 149,131 bytes of history from October, `GOAL-RUN.md` about 32,000 against 20,000. Read only the head of `RESUME.md` at a start. **#633**, which removes it, is item 2. The planner's own PR takes `RESUME.md` and the #164 and #166 resolutions off the start read list (#884 issuecomment-7998652745).

### Waiting

- **On Ben:** `session-dispatch`, typed in this manager's chat (Next 1). The queue is empty.
- **On the planner:** the ruling on #633 (Next 2), and the PR on this role's file (item 3 of the planner's own Next list: `RESUME.md`, #164 and #166 leave the start read list).
- **On a builder:** nothing.
- Two lines on VS Code in Ben's private `preferences.md` were offered for a commit and not answered; do not press.

### In flight

- No builder of this manager runs.
- Open PRs, none of them this manager's: #901 and #905 (app lane); #928 (#879, etl lane); #865 (draft, planner, #673); #827 (draft, #473, parked, etl lane); #563 (#556, Power BI backlog, app lane).
- Background tasks: none.

### The ground, read 2026-12-24

- `main` is at `1e5733f` (PR #923); its `tests` run was still going at this save, and `b9c3356` before it is green (`storage-pg`'s slow runs are not looked into, #851 issuecomment-8003602524). The main checkout is one commit behind, at `b9c3356`, with no uncommitted edit: pull it once `session-dispatch` is typed. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green from 2026-12-21 to 2026-12-23, all three Chains. From `026f4a1` the workflows run on Python 3.15 and install from the lock. `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (#848).
- The main checkout's `.venv` is Python 3.15.3. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (queue id `31d28da9-ae43-4341-94f2-58724f1c64bc`), tools-owner-queue-manager, tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- **The owner-queue mod is 0.14.0** (benjamininja/skills-plugins-hooks-agents#429, merged as `6491d6b`, live since 2026-12-24). A new session claims its role by its start line, and the claim moves its queue entries to the new id. The first claim moves nothing, since older records hold no kind: each dynasty role session with an open entry sends its new id here once, and this manager re-keys its `Session:` lines.
- **Merge without `--delete-branch`** until the tools rule text is settled: with it, `gh` 2.108 also removes the worktree that holds the PR's branch, past `closeout.py`'s checks (benjamininja/skills-plugins-hooks-agents#389 issuecomment-8035645691). This repository deletes the head branch on GitHub at a merge by itself.
- **Long text stays out of shell commands.** The git guard reads a heredoc too: on 2026-12-24 it refused two calls as a push to `main` over their text. Write the text with the file editor, and send a commit and a push each in its own call.
- **Before any `closeout.py --branches --apply`:** since benjamininja/skills-plugins-hooks-agents#424 (plugin 0.9.7; 0.9.8 is live) it also deletes merged PRs' branches on GitHub. Ben's word for it, at every closeout, is given (#237 issuecomment-8037268806).
- The first merge of a migration with another migration PR open: look whether `stale-prs` could post its status, and post what was seen on #826 (PR #904 issuecomment-8033669974).
- tools-builder-manager's notices before a pull that changes shared rules come to this manager alone; one that changes something under running builders goes to all three managers (#884, the planner's comment of 2026-12-24).
- The no-go dispatches of the second trial, for the planner's count on #746 by 2027-01-18: #859, merged with no finding, nothing wrong; #604, PR #881, merged with no finding, nothing wrong; #878, PR #883, merged with two advisories, nothing wrong; #408, PR #892, merged with no finding, nothing wrong; #589 (PR #893), #637 (PR #891) and #568 (PR #894), merged with no blocking finding, nothing wrong.
- The Saturday load of Ben's export, counts on #770 (carried, not re-checked).
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- count of worktrees, 2026-12-23: merged and still there 1; no commit of its own 0; unknown 0; open PR 2; locked 0; no readable HEAD 0; refused for another reason 2; outside the folder 0. count of loose branches: all 0.
- The session-dispatch plugin's 0.9.6 is live since 2026-12-23; 0.9.2 came before it (benjamininja/skills-plugins-hooks-agents#412); since 0.9.0 (benjamininja/skills-plugins-hooks-agents#406) it warns a role session at 215,000 and 250,000 tokens; builders started after its pull load it, the six running ones do not (told by tools-builder-manager, not checked).
- A script that imports a notebook module runs from the worktree it tests: the bootstrap puts the current folder's `notebooks/` first, so from the main checkout it loads the wrong modules.
- Before a local full test run: ask tools-builder-manager for the machine line.
- While a reviewer runs, the manager stays in its folder: moving into a worktree refuses the reviewers' shell (PR #889 issuecomment-7996059441).

### Decided since the last merged state PR

- 2026-12-24: the three leftover branches go, and the sweep runs at every closeout, merged branches on GitHub included (Ben, by button; #237 issuecomment-8037268806).
- 2026-12-24: PR #922 merged at `82f171e` on Ben's word, as `4ac3439` (#568's allow rule; PR #922 issuecomment-8036174521, #568 issuecomment-8036463923). Its worktree, branches and queue entry are removed on the same word.
- 2026-12-24: the leftover branch `worktree-b884-lane-rules` is gone and its queue entry removed (#884 issuecomment-8035876097).
- 2026-12-24: PR #914 merged at `bc101b2` on Ben's word, as `10919c6` (#912 closed; PR #914 issuecomment-8035225129). Its worktree and branches are removed on the same word.
- 2026-12-24: PR #910 merged at `8381a6e` on Ben's word, as `5f09885` (#826 closed; PR #910 issuecomment-8034395331). Its worktree and branch are removed on the same word.
- 2026-12-23: the lane rules, all five, by Ben's button in the planner's chat (#884 issuecomment-8005577923); PR #903 merged at `d6e64a4` on Ben's word, as `23194e8` (PR #903 issuecomment-8006592969). Its worktree is removed. The review's one advisory, F1, is the planner's to propose.
- 2026-12-23: PR #888 merged at `59653ef` on Ben's word ("Yes, if no breach", PR #888 issuecomment-7998989934) after the planner's read, as `0accb10` (#876 closed), and `b876-notify` closed out on the same word.
- 2026-12-23: PR #896 merged at `fc2700d` on Ben's word, as `c325b9d` (PR #896 issuecomment-7998990675).
- 2026-12-23: the merged worktree of `docs/lanes-goal-run` removed on Ben's word (PR #890 issuecomment-7998991362).
