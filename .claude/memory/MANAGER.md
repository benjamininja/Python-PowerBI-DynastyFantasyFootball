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
- **This manager's own worktree:** a session started in the main checkout
  enters the state branch's worktree with `EnterWorktree` before it
  writes there, and leaves it with keep (Ben, by button, 2026-12-23).
  While a reviewer runs, the manager stays out of a worktree: moving
  refuses the reviewer's shell (PR #889 issuecomment-7996059441). A new
  worktree has no `.venv`, and the commit hooks stop there: make a
  throwaway one, never a junction.
- **Shell calls.** Long text stays out of a command: the git guard reads a
  heredoc too and can take it for a push to `main`. A push goes in its own
  call. A `cd` carries over, so use `git -C` or an absolute path. In Git
  Bash a `rev:path` argument needs `MSYS_NO_PATHCONV=1` first.
- **A script that imports a notebook module** runs from the worktree it
  tests: the bootstrap puts the current folder's `notebooks/` first. In a
  light environment a notebook runs with `-m nbconvert`; `-m jupyter
  nbconvert` fails there.
- **A step for Ben's hands:** `.ps1` files run in his terminal since
  2026-12-25 (#976), and the main checkout has no `.env` file (#953
  issuecomment-8069381178).

## Current

**Saved:** 2026-12-25, about 15:56Z, session `74613460-777d-4062-87e0-675404edc714` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), started by Ben's clear and start line. Not prepared yet: the day's last pull is open. It has not compacted since its clear. Ben typed `session-dispatch` in this chat on 2026-12-25, after that clear. **Accuracy pass** made at 15:55Z: each item below was read against its record on GitHub. Not checked: whether the clear moves this manager's queue role by itself. Current block: 43 lines, 4285 bytes. Read list: about 45,400 bytes (the count by file: #633 issuecomment-8070460157).

### Next (in order)

1. **Pull the main checkout** if a PR merged after `205877a`, and read `main`'s last finished `tests` run.
2. **The queue entry for #953** (dff-etl-manager's, Ben's hands). If Ben pastes the run's output in this chat, it goes to dff-etl-manager word for word. The entry leaves the queue once its result is on the ticket.
3. **#633 part 2,** when dff-planner's PR is open: one document review here, then Ben's merge word. #976 closes with it.
4. **#984** (`check_pii.py` on a file it did not scan): Ben's choice through dff-planner, then its tier. Then it is this manager's to dispatch.
5. **Nothing else is ready** in `lane:general` or `lane:docs`: #895 and #620 are backlog, #814 is held, #237 has no open box, and the rest are owner-led or have no build tier. The order of all work: #884 issuecomment-8046088876 and issuecomment-8070080540.

### Waiting

- **On Ben:** the clear, or dff-planner's reset. This manager raised no queue entry. The queue holds one, dff-etl-manager's action for #953 (`Session:` `1f6768d5-cc89-4816-ab11-8794bdbc3285`).
- **On dff-planner:** #633 part 2, with the lines on `RESUME.md` and `--delete-branch`; the tier of #984; whether `GOAL-RUN.md`, about 4,600 bytes over its budget, is cut (#633 issuecomment-8070460157).

### In flight

- Builders: none. `b977-pii-outside` is closed out (PR #983).
- Open PRs of this manager: none. The others belong elsewhere: #974 (etl lane), #982 and #901 (app lane), #865 (draft, planner, #673), #827 (draft, #473, parked), #563 (#556, backlog).
- Background tasks: a watch on `main`'s `tests` run on `205877a`. No reviewer runs.

### The ground

- The main checkout is level with `main` at `205877a`. Its `tests` run had not finished at this save; `70b1adb` before it is green. `etl-daily` was green on each day from 2026-12-21 to 2026-12-24; the run of 2026-12-25 had not started.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, owner-led).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`).

### Reads and checks due

- **By 2027-01-18:** the go-word trial ends (low and haiku, not held). Each no-go dispatch of this manager gets a line on #746, below issuecomment-8070459777; the last is #977.
- **At the first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974). No migration has merged since 2026-12-23.
- **At each closeout:** the branch sweep runs with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last run: 2026-12-25, a dry run after PR #983, nothing to delete.
- **After a reset:** look at this manager's own queue entries and re-key them by hand; the mod may not have claimed the role (benjamininja/skills-plugins-hooks-agents#443).
- **A pull notice** for the shared rules comes from tools-builder-manager to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525).

### Decided since the last merged state PR (PR #971, 2026-12-25)

- PR #983 merged on Ben's word (PR #983 issuecomment-8070417717).
