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

**Saved:** 2026-12-24, about 20:10Z, session `6e2287e0-9d21-41dd-9530-fe0da4005f2f` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), prepared for its clear: past the 215K line after its start-up reads, one question to Ben and one draft PR (item 1). It has not compacted since its clear. Ben typed `session-dispatch` in it on 2026-12-24, between 19:43Z and 19:48Z. Current block: 81 lines, about 13,500 bytes. Read list: about 202,000 bytes, of which `RESUME.md` is about 149,000 (item 9). To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep.

### Next (in order)

1. **PR #948, the trim of `GOAL-RUN.md`: a draft that waits for its document review** (Refs #633; head `d979ff8`, branch `docs/goal-run-trim`; issuecomment-8045006440). Ben's decision, by button: "Trim it now" (issuecomment-8044778013). The PR body's table says where each removed line stands now. **Next action, in this order:** read CI at its head and mark it ready; start one document review (`session-rules`, `references/code-review.md`); send dff-planner the findings to rule, the wording of F1 included; then Ben's merge word by button, at its head. After the merge its worktree `goal-run-trim` and its branch go on the same word.
   - The merge question tells Ben two things: the file is still 4,057 bytes over its budget of 20,000, and a further cut would take rule text that is in force; and the saving is about 2,000 tokens a start, not the 3,000 the first button said.
   - It carries F1 of PR #914 (issuecomment-8035129486), the clause for `scripts/reproof.py` in the closed list.
2. **#633 part 3, the end of `RESUME.md`: the inventory is done** (#633 issuecomment-8043960992). It lists eight facts to move with a home for each, where every old standing rule stands now, and each line that names the file. **Next action,** once the planner's own PR has taken `RESUME.md` and the #164 and #166 resolutions off the start read list (#884 issuecomment-7998652745): the plan to Ben by button, then one PR of this manager that moves the facts, removes the file and corrects those lines. Ben's word merges it.
   - The planner's PR is item 3 of Next in its state file, and it takes Ben's yes to its plan first. It was not open at 20:09Z.
   - `GOAL-RUN.md`'s lines move with PR #948: search it for `RESUME.md` again.
   - Part 2 is the planner's own PR. It takes F12, F15, F16 and F17 of the review with it (#633 issuecomment-8040336136), dff-etl-manager gives the turn for `docs/data_model.yml`, and the merge needs Ben's word.
   - #895 comes after part 2, since both edit `CLAUDE.md` (backlog, so it needs Ben's word).
3. **Nothing else** in `lane:general` or `lane:docs` is ready, read again 2026-12-24 at 19:48Z: #895 and #620 are backlog, #814 is held, the rest are owner-led or have no build tier. #237, the standing cleanup ticket, has no open box left (issuecomment-8043005083). #942, #944 and #945 are `lane:app`; #935 and #946 have no lane label yet.
4. **Lanes** (#884): dff-etl-manager and dff-app-manager run since 2026-12-23. This manager takes `lane:general` and `lane:docs` only. With more than one manager, no merge goes in until the `tests` run on `main`'s newest commit is green (`GOAL-RUN.md`, "Lanes"). The order of all work: #884 issuecomment-7998651855.
5. **`CLAUDE.md` still names `--delete-branch`** in its Git rule, against the merge line under Reads. The wording it waited for is settled (benjamininja/skills-plugins-hooks-agents#445), so the line can change now: the planner's PR, told again 2026-12-24.
6. **The bot host's** Python and lock stay parked with #875 (owner-led); the token check of its first start is there too.
7. **The owner's queue:** the other managers send ready entries here, each with its own id on the `Session:` line. Migrations are the etl manager's turn to give.
8. **State PRs:** PR #896 merged. GitHub deletes this branch at each such merge, so take `main` in and push it again right after. The next one is at a later check-in with Ben.
9. **The read list is over its budget** (tools #390): `RESUME.md` is 149,131 bytes of history from October, and `GOAL-RUN.md` 31,537 until PR #948 merges, then 24,057, against 20,000. Read only the head of `RESUME.md` at a start. A start alone brings this manager near the 215K line, so it closes about one item a session until the list is shorter (five measurements, the last at issuecomment-8045006440). The planner's PR on the role file and item 2 are what shortens it.

### Waiting

- **On Ben:** the clear. The queue holds no entry, read at 19:48Z.
- **On the planner:** its PR on this role's file, which frees item 2; #633 part 2; a ruling on lines 1395, 1465 and 379 of the inventory (item 2): two open faults with no ticket in the etl lane, and a small fix to `check_pii.py`; the `CLAUDE.md` line (item 5). The findings on PR #948 come to it once the review has run (item 1).
- **On a builder:** nothing.
- Two lines on VS Code in Ben's private `preferences.md` were offered for a commit and not answered; do not press.

### In flight

- Builders: none.
- Open PRs: #948 (this manager's, a draft, item 1). None of the others is this manager's: #901 and #943 (app lane); #928 and #938 (etl lane); #865 (draft, planner, #673); #827 (draft, #473, parked, etl lane); #563 (#556, Power BI backlog, app lane).
- Background tasks: none.

### The ground, read 2026-12-24

- `main` is at `7986a71` (PR #937), its `tests` run is green, and the main checkout is level with it (read again 20:09Z). The day's data refresh is `4fa81c9`. `storage-pg`'s slow runs are not looked into (#851 issuecomment-8003602524). The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `etl-daily` is green from 2026-12-21 to 2026-12-24; the three Chains of the last run were not read one by one. The workflows run on Python 3.15 and install from the lock. `02j` still needs `04p`, so a `fantrax_core` failure can hold `nflverse` again (#848).
- The main checkout's `.venv` is Python 3.15.3. In a light environment a notebook runs with `-m nbconvert`, not `-m jupyter nbconvert`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, queue id `ba9ff40c-b011-4a0a-a3c0-e97d11d50e7b` since its clear of 2026-12-24; read it again in the Saved line of its state file, #884 issuecomment-8044481099), tools-owner-queue-manager, tools-planner, dugout-standard-builder-manager, dugout-standard-planner, personal-assistant, recovery-and-research. Message them by name.

### Reads and checks due

- **Every hand-over of this manager gives Ben three lines,** each in its own code block, beside the one line to dff-planner: `/clear`, the start line with the stop text, the `session-dispatch` command (Ben, by button, 2026-12-24; the text: benjamininja/skills-plugins-hooks-agents#417 issuecomment-8039383263).
- **A start line with no `cross-session-message` tag is Ben's own,** also in this chat, which dff-planner once opened: end the turn at once and wait for his command. It worked that way on 2026-12-24 at 17:22Z and 18:38Z.
- **After a reset,** not a clear, read `references/reset.md` in the first turn. The rules of benjamininja/skills-plugins-hooks-agents#437 are live, and those of benjamininja/skills-plugins-hooks-agents#445 since 2026-12-24.
- **The owner-queue mod is 0.14.0** (benjamininja/skills-plugins-hooks-agents#429): a new session claims its role by its start line, and the claim moves its queue entries to the new id. The first claim moves nothing: each dynasty role session with an open entry sends its new id here once, and this manager re-keys its `Session:` lines.
- **Merge without `--delete-branch`** (benjamininja/skills-plugins-hooks-agents#445): with it, `gh` 2.108 also removes the worktree that holds the PR's branch, past `closeout.py`'s checks. This repository deletes the head branch on GitHub at a merge by itself. Since the same PR, `closeout.py` refuses every `state/` branch and worktree, and Ben's merge word for a role's own PR covers removing that PR's worktree.
- **Long text stays out of shell commands.** The git guard reads a heredoc too: on 2026-12-24 it refused two calls as a push to `main` over their text. Write the text with the file editor, and send a commit and a push each in its own call.
- **The branch sweep** (`closeout.py --branches`, a dry run, then `--apply`) runs at every closeout with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Third run done 2026-12-24 (#237 issuecomment-8044309742).
- The first merge of a migration with another migration PR open: look whether `stale-prs` could post its status, and post what was seen on #826 (PR #904 issuecomment-8033669974).
- tools-builder-manager's notices before a pull that changes shared rules come to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525).
- The no-go dispatches of the second trial, for the planner's count on #746 by 2027-01-18: #859, #604 (PR #881), #408 (PR #892), #589 (PR #893), #637 (PR #891) and #568 (PR #894), merged with no blocking finding, nothing wrong; #878 (PR #883), merged with two advisories, nothing wrong; #633 part 1 (PR #933), merged with no blocking finding and none of the four marks of a dispatch that went wrong, but sent back twice for its text, once over a sentence that was wrong in the manager's own brief.
- The Saturday load of Ben's export, counts on #770 (carried, not re-checked).
- Advisor baseline (2026-11-29): security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- count of worktrees, 2026-12-24 at 18:30Z: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 4; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: all 0.
- **Every builder start needs 7,168 MB of available memory,** at any count of builders (benjamininja/skills-plugins-hooks-agents#435); this project's `dispatch.json` sets no `memoryFloors`, so it holds here. The context alarm speaks at 215,000 tokens and, since benjamininja/skills-plugins-hooks-agents#446, again at the end of a turn after every 20,000 more, for builders too.
- A script that imports a notebook module runs from the worktree it tests: the bootstrap puts the current folder's `notebooks/` first, so from the main checkout it loads the wrong modules.
- Before a local full test run: ask tools-builder-manager for the machine line.
- While a reviewer runs, the manager stays in its folder: moving into a worktree refuses the reviewers' shell (PR #889 issuecomment-7996059441).
- **A `cd` in a shell call carries over** and moves this session into that folder; the app then bars the way back to the main checkout. Use `git -C`, `-Project` or an absolute path. A worktree with a session in it cannot be closed out.

### Decided since the last merged state PR

- 2026-12-24: `GOAL-RUN.md` is trimmed now, in a PR of its own, not with part 3 of #633 (Ben, by button; #633 issuecomment-8044778013).
- 2026-12-24: PR #933 merged at `b474ef4` on Ben's word, as `35b2f63` (#633 part 1; PR #933 issuecomment-8042456830), with the four ignore lines he was shown. The worktree and branch of its builder are removed on the same word.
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
