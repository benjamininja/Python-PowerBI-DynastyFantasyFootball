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

**Moved,** 2026-12-26, about 14:30Z. This session is `dff-docs-manager` now (Ben, #884 issuecomment-8095387734). Its state is
`.claude/memory/DOCS-MANAGER.md` on the branch `state/dff-docs-manager`. Nothing is saved here any more;
the last full block is in this file's git history.
