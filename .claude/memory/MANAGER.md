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

**Saved:** 2026-12-24, about 17:05Z, session `0642f032-a9fa-4ff8-86b6-158303bb3867` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), prepared for its clear, past the firm 250K line (about 260K). It has not compacted since its clear. Ben typed `session-dispatch` in it on 2026-12-24 at about 16:27Z. Current block: 83 lines, about 13,900 bytes. Read list: about 202,000 bytes, of which `RESUME.md` is about 149,000 (item 10). To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep.

### Next (in order)

1. **#633 part 1, PR #933: start a fresh builder for a text fix.** The code review at `0a1bcb7` found nothing blocking, but the code contradicts eleven claims of the new note and one is half told, and the ticket's first done condition is that there are none (findings and rulings: PR #933 issuecomment-8040260690). The brief is on the ticket (#633 issuecomment-8040336136): same branch, same go, tier low, light, not heavy, no profile.
   - The first builder (short id `10d8addd`) is idle past its context limit; its commits are pushed and its worktree was clean at 16:30Z. By `references/dispatch.md`, "Follow up": `claude stop 10d8addd`, check that its row is gone, then `dispatch.ps1` with `-Project` set to the main checkout, the same name, `-NoSetup` and the brief in a file, the dry run first. One lane line on the ticket before it;
   - `main` moved to `c7a8909` (PR #931, the trade page) after the review; the brief has the builder take `main` in and check the note's cap sentences against it;
   - when the new head is green, read the checks once, hold each corrected sentence against the code, run the ticket's proofs and post them. No finding was blocking, so there is no re-check round;
   - then ask Ben for the merge word by button, since `docs/`, `mouserat_trade-bud/`, `.gitignore` and `CONTRIBUTING.md` are not on the closed list. Show him the four exact ignore lines: they are stricter than the option he read. Name the closeout of `b633-trade-note` in the same question, since an earlier session id of this manager dispatched it (`GOAL-RUN.md`, "Closing out another session's builder").

   **A ticket to file,** `Tier: unset`, its number to dff-planner: from review finding F2, `test_no_pick_prices_above_its_anchoring_pool` asserts only 100, not the best player of the pool. Part 2 is the planner's PR, after part 1; F12, F15, F16 and F17 are listed for it in the same ticket comment. Part 3 is item 10. #895 comes after part 2, since both edit `CLAUDE.md` (backlog, so it needs Ben's word).
2. **F1 of PR #914** (issuecomment-8035129486): a clause for `scripts/reproof.py` in the closed list. The planner's to propose, for the next `GOAL-RUN.md` PR.
3. **Nothing else** in `lane:general` or `lane:docs` is ready, read again 2026-12-24: #895 and #620 are backlog, #814 is held, #237 is standing cleanup, the rest are owner-led. #932 has no tier and no lane label yet; they are the planner's to set. `session-dispatch` is typed by Ben again after each clear.
4. **Lanes** (#884): dff-etl-manager and dff-app-manager run since 2026-12-23. This manager takes `lane:general` and `lane:docs` only. With more than one manager, no merge goes in until the `tests` run on `main`'s newest commit is green (`GOAL-RUN.md`, "Lanes"). The order of all work: #884 issuecomment-7998651855.
5. **`CLAUDE.md` still names `--delete-branch`** in its Git rule, against the first line under Reads. It may change once the tools planner settles the wording; told to the planner, 2026-12-24.
6. **The bot host's** Python and lock stay parked with #875 (owner-led); the token check of its first start is there too.
7. **The owner's queue:** the other managers send ready entries here, each with its own id on the `Session:` line. Migrations are the etl manager's turn to give.
8. **#522, #523 and #473 brief 4** are the etl lane's now and wait for the planner (its own Next list has them; #473's pushed commits are in draft PR #827).
9. **State PRs:** PR #896 merged. GitHub deletes this branch at each such merge, so take `main` in and push it again right after. The next one is at a later check-in with Ben.
10. **The read list is over its budget** (tools #390): `RESUME.md` is 149,131 bytes of history from October, `GOAL-RUN.md` about 32,000 against 20,000. Read only the head of `RESUME.md` at a start. A start alone now brings this manager to the 215K line, so it closes about one item a session until the list is shorter (#633 issuecomment-8039200677). **#633 part 3** removes it: first the planner's own PR takes `RESUME.md` and the #164 and #166 resolutions off the start read list (#884 issuecomment-7998652745), then this manager moves what in it is still true and stands nowhere else, corrects `GOAL-RUN.md`'s lines on it and removes the file.

### Waiting

- **On Ben:** nothing now; the queue was empty at 16:26Z. Coming later: the merge word for PR #933.
- **On the planner:** this manager's reset; the PR on this role's file (item 3 of the planner's own Next list: `RESUME.md`, #164 and #166 leave the start read list), asked for early (item 10); and Next 2.
- **On a builder:** nothing runs. The fresh builder for PR #933 is not started (Next 1).
- Two lines on VS Code in Ben's private `preferences.md` were offered for a commit and not answered; do not press.

### In flight

- Builder `b633-trade-note` (short id `10d8addd`), #633 part 1, branch `worktree-b633-trade-note`: idle past its context limit, to be replaced (Next 1). PR #933 is open at `0a1bcb7`: every required check passed, reviewed, back for a text fix.
  Session `037e5bfb-3e13-4bba-b3db-2a5a13d6015e` of this same chat dispatched it. After a reset or a clear this manager still counts as that session (`references/reset.md`, "Builders"). Its worktree stays until its work is committed and merged.
- Open PRs, none of them this manager's: #901 (app lane); #928 (#879, etl lane); #865 (draft, planner, #673); #827 (draft, #473, parked, etl lane); #563 (#556, Power BI backlog, app lane).
- Background tasks: none.

### The ground, read 2026-12-24

- `main` is at `c7a8909` (PR #931, merged by the app lane); its `tests` run was not read. The main checkout was at `18aa4ae` at 16:26Z with no uncommitted edit: pull it at the next start. `storage-pg`'s slow runs are not looked into (#851 issuecomment-8003602524). The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green from 2026-12-21 to 2026-12-23, all three Chains. From `026f4a1` the workflows run on Python 3.15 and install from the lock. `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (#848).
- The main checkout's `.venv` is Python 3.15.3. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, queue id `2890dbfb-3145-451a-aff2-a8c95f8ddd2f`), tools-owner-queue-manager, tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- **Every hand-over of this manager gives Ben three lines,** each in its own code block, beside the one line to dff-planner: `/clear`, the start line with the stop text, the `session-dispatch` command (Ben, by button, 2026-12-24; the text: benjamininja/skills-plugins-hooks-agents#417 issuecomment-8039383263).
- **A start line with no `cross-session-message` tag is Ben's own,** also in this chat, which dff-planner once opened: end the turn at once and wait for his command. On 2026-12-24 this manager took it for another session's and read on. It did nothing but read.
- **The tools rules changed on 2026-12-24** (benjamininja/skills-plugins-hooks-agents#437, live as `e9cc889`): no compact is planned. At 215K a manager does the whole prep, sends dff-planner one line with the pushed head and waits for its reset; in the first turn after one it reads `references/reset.md`. The line with both heads from tools-builder-manager had not come at this save.
- **The owner-queue mod is 0.14.0** (benjamininja/skills-plugins-hooks-agents#429, merged as `6491d6b`, live since 2026-12-24). A new session claims its role by its start line, and the claim moves its queue entries to the new id. The first claim moves nothing, since older records hold no kind: each dynasty role session with an open entry sends its new id here once, and this manager re-keys its `Session:` lines.
- **Merge without `--delete-branch`** until the tools rule text is settled: with it, `gh` 2.108 also removes the worktree that holds the PR's branch, past `closeout.py`'s checks (benjamininja/skills-plugins-hooks-agents#389 issuecomment-8035645691). This repository deletes the head branch on GitHub at a merge by itself.
- **Long text stays out of shell commands.** The git guard reads a heredoc too: on 2026-12-24 it refused two calls as a push to `main` over their text. Write the text with the file editor, and send a commit and a push each in its own call.
- **The branch sweep** (`closeout.py --branches`, a dry run, then `--apply`) runs at every closeout with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). First run done 2026-12-24.
- The first merge of a migration with another migration PR open: look whether `stale-prs` could post its status, and post what was seen on #826 (PR #904 issuecomment-8033669974).
- tools-builder-manager's notices before a pull that changes shared rules come to this manager alone; one that changes something under running builders goes to all three managers (#884, the planner's comment of 2026-12-24).
- The no-go dispatches of the second trial, for the planner's count on #746 by 2027-01-18: #859, merged with no finding, nothing wrong; #604, PR #881, merged with no finding, nothing wrong; #878, PR #883, merged with two advisories, nothing wrong; #408, PR #892, merged with no finding, nothing wrong; #589 (PR #893), #637 (PR #891) and #568 (PR #894), merged with no blocking finding, nothing wrong; #633 part 1, PR #933, back for a text fix after a review with no blocking finding.
- The Saturday load of Ben's export, counts on #770 (carried, not re-checked).
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- count of worktrees, 2026-12-24 at 16:59Z: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 3; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: all 0.
- **Every builder start needs 7,168 MB of available memory,** at any count of builders, since benjamininja/skills-plugins-hooks-agents#435 (`71d6bae`, live in the tools checkout); this project's `dispatch.json` sets no `memoryFloors`, so it holds here. At the #633 dispatch 10,034 MB was available beside four live builders. The context alarm speaks at 215,000 and 250,000 tokens.
- A script that imports a notebook module runs from the worktree it tests: the bootstrap puts the current folder's `notebooks/` first, so from the main checkout it loads the wrong modules.
- Before a local full test run: ask tools-builder-manager for the machine line.
- While a reviewer runs, the manager stays in its folder: moving into a worktree refuses the reviewers' shell (PR #889 issuecomment-7996059441).
- **A `cd` in a shell call carries over** and moves this session into that folder; the app then bars the way back to the main checkout. Use `git -C`, `-Project` or an absolute path. On 2026-12-24 it put this session into a builder's worktree, and a worktree with a session in it cannot be closed out.

### Decided since the last merged state PR

### Decided since the last merged state PR

- 2026-12-24: the reference notes stay in `docs/reference/`, with a narrower ignore rule (Ben, by button; #633 issuecomment-8038653667).
- 2026-12-24: the three leftover branches of #237 are deleted, and the sweep runs at every closeout, merged branches on GitHub included (Ben, by button; #237 issuecomment-8037268806, result issuecomment-8037350692).
- 2026-12-24: PR #922 merged at `82f171e` on Ben's word, as `4ac3439` (#568's allow rule; PR #922 issuecomment-8036174521, #568 issuecomment-8036463923). Its worktree, branches and queue entry are removed on the same word.
- 2026-12-24: the leftover branch `worktree-b884-lane-rules` is gone and its queue entry removed (#884 issuecomment-8035876097).
- 2026-12-24: PR #914 merged at `bc101b2` on Ben's word, as `10919c6` (#912 closed; PR #914 issuecomment-8035225129). Its worktree and branches are removed on the same word.
- 2026-12-24: PR #910 merged at `8381a6e` on Ben's word, as `5f09885` (#826 closed; PR #910 issuecomment-8034395331). Its worktree and branch are removed on the same word.
- 2026-12-23: the lane rules, all five, by Ben's button in the planner's chat (#884 issuecomment-8005577923); PR #903 merged at `d6e64a4` on Ben's word, as `23194e8` (PR #903 issuecomment-8006592969). Its worktree is removed. The review's one advisory, F1, is the planner's to propose.
- 2026-12-23: PR #888 merged at `59653ef` on Ben's word ("Yes, if no breach", PR #888 issuecomment-7998989934) after the planner's read, as `0accb10` (#876 closed), and `b876-notify` closed out on the same word.
- 2026-12-23: PR #896 merged at `fc2700d` on Ben's word, as `c325b9d` (PR #896 issuecomment-7998990675).
- 2026-12-23: the merged worktree of `docs/lanes-goal-run` removed on Ben's word (PR #890 issuecomment-7998991362).
