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
- **session-dispatch** is typed by Ben in a session before any dispatch,
  merge, resume or closeout, or carries over a reset by dff-planner
  (`session-rules`, `references/reset.md`).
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

**Saved:** 2026-12-25, about 15:05Z, session `1600daaa-0c2d-481c-85ce-a5780e9b48e5` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), started by dff-planner's reset at about 14:10Z. **Prepared for its clear**, at about 300,000 tokens. It has not compacted since its clear. Ben typed `session-dispatch` in this chat on 2026-12-25, at about 12:45Z; the word was carried over by the reset. Current block: 55 lines, about 8,300 bytes. Read list: about 57,000 bytes before PR #948 and PR #956, not counted again. To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep.

### Next (in order)

1. **Pull the main checkout** when PR #938 is in: dff-etl-manager asked for one more pull after it. This manager merges nothing before that PR (its message of 2026-12-25; the last pull was to `bfe1e88`).
2. **The queue entry for #953** (dff-etl-manager's, Ben's hands): its text was corrected twice after Ben's tries, #953 issuecomment-8069381178. If Ben pastes the output in this chat, it goes to dff-etl-manager word for word. The entry leaves the queue once its result is on the ticket.
3. **Nothing is ready to dispatch** in `lane:general` or `lane:docs` (labels read 2026-12-25, 14:40Z): #895 and #620 are backlog, #814 is held, the rest are owner-led or have no build tier. #237, the standing cleanup ticket, had no open box at 12:47Z. When #633 part 2 is open as the planner's PR, it gets one document review here, and then Ben's word.
4. **Lanes** (#884): dff-etl-manager and dff-app-manager are running, with builders out. This manager takes `lane:general` and `lane:docs` only. The order of all work: #884 issuecomment-8046088876.

### Waiting

- **On Ben:** the clear, or dff-planner's reset. The owner's queue holds two entries, neither raised by this manager: dff-planner's decision on the Contracts page (#960, `Session:` `806ff507-fe51-49d9-90bb-81d753927f48`) and dff-etl-manager's action for #953 (`Session:` `5515d9f9-c07a-493d-a33f-9c1308262bc7`).
- **On dff-planner** (all but the last on #633 issuecomment-8068940517): the lines of the manager's role file and of the `mrp-dff-code-review` skill that still name `RESUME.md`; a ticket or a no for each of three faults (`check_pii.py` on an outside file, the claim and drop order in `02d`, unchecked `--steps` names); part 2 of #633, with F12, F15, F16 and F17 (#633 issuecomment-8040336136) and #895 after it. Last: `CLAUDE.md` line 133 and `CONTRIBUTING.md` lines 109 and 178 still name `--delete-branch` for a hand merge, against the merge line under Reads.
- **On a builder:** nothing.

### In flight

- Builders: none of this manager's.
- Open PRs of this manager: none. The others belong elsewhere: #938 and #974 (etl lane); #901, #972 and #973 (app lane); #865 (draft, planner, #673); #827 (draft, #473, parked, etl lane); #563 (#556, backlog, app lane). The lanes open and merge more through the day.
- Background tasks: none. No reviewer runs.

### The ground

- The main checkout is level with `main` at `bfe1e88`. Its `tests` run, and the one on `93a590e`, had not finished at 15:02Z; `01e7a18` before them is green. `etl-daily` was green on each day from 2026-12-21 to 2026-12-24; the run of 2026-12-25 had not started at 15:02Z. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- `GOAL-RUN.md` is about 4,600 bytes over its budget of 20,000. A further cut takes rule text in force, so it needs a decision of Ben's, not a trim (PR #948).
- The workflows and the main checkout's `.venv` are on Python 3.15 and install from the lock. In a light environment a notebook runs with `-m nbconvert`; `-m jupyter nbconvert` fails there.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, owner-led).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`; its queue id stands in its own state file), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`, queue id `b94b0d2b-328a-40c9-8147-dd8d383e3671`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`), and by name dugout-standard-builder-manager, dugout-standard-app-manager and dugout-standard-docs-manager. A clear changes a queue id, never a `local_` id.

### Reads and checks due

- **Every hand-over of this manager gives Ben four lines to type,** each in its own code block, beside the one line to dff-planner: `/clear`, the full path of this file on the PC, the start line with the stop text, the `session-dispatch` command (Ben, by button, 2026-12-24; benjamininja/skills-plugins-hooks-agents#417 issuecomment-8039383263). The start line is also written to the owner-queue mod's `start-lines` folder, under the session's id, as the mod's note at the start asks.
- **Merge without `--delete-branch`** (benjamininja/skills-plugins-hooks-agents#445): with it, `gh` also removes the worktree that holds the PR's branch, past `closeout.py`'s checks. GitHub deletes the head branch at a merge by itself.
- **The branch sweep** (`closeout.py --branches`, a dry run, then `--apply`) runs at every closeout with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last run: 2026-12-25, a dry run after PR #969, nothing to delete.
- **The first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974). No migration has merged since 2026-12-23.
- tools-builder-manager's notices before a pull that changes shared rules come to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525).
- **The no-go dispatches of the second trial,** for the planner's count on #746 by 2027-01-18: #859, #604 (PR #881), #878 (PR #883), #637 (PR #891), #408 (PR #892), #589 (PR #893), #568 (PR #894) and #633 part 1 (PR #933). All are merged, and none has a mark of a dispatch that went wrong. #633 part 1 went back twice for its text, once over a sentence that was wrong in the manager's own brief.
- **Every builder start needs 7,168 MB of available memory** (benjamininja/skills-plugins-hooks-agents#435); this project's `dispatch.json` sets no `memoryFloors`.
- **Long text stays out of shell commands.** The git guard reads a heredoc too and can take it for a push to `main`. Write the text with the file editor, and send a push in its own call.
- A script that imports a notebook module runs from the worktree it tests: the bootstrap puts the current folder's `notebooks/` first.
- While a reviewer runs, the manager stays in its folder: moving into a worktree refuses the reviewers' shell (PR #889 issuecomment-7996059441).
- **A first document review reads about 305,000 tokens, a re-check of one finding about 61,000** (PR #948 and PR #956, 2026-12-25). A document review of a small text PR read about 102,000 (PR #969). Name the few files a re-check needs.
- **After a reset, look at this manager's own queue entries** and re-key them by hand: the mod may not have claimed the role (benjamininja/skills-plugins-hooks-agents#443 issuecomment-8068474970).
- **A step for Ben's hands is tried against Ben's terminal first:** `.ps1` files are refused there, so a command calls `.venv\Scripts\python.exe` by its full path, and the main checkout has no `.env` file (#953 issuecomment-8069381178).
- **A new worktree of this manager's own has no `.venv`,** and the commit hooks stop there. Make a throwaway one (`preferences-detail.md`, "Python and a commit hook inside an agent worktree"), never a junction.
- **A `cd` in a shell call carries over,** and the app then bars the way back to the main checkout. Use `git -C`, `-Project` or an absolute path. Inside a worktree a git command for another folder is refused, and a worktree with a session in it cannot be closed out.

### Decided since the last merged state PR (PR #971, 2026-12-25)

Nothing yet.
