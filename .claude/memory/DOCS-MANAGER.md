# DOCS-MANAGER — the docs manager's state

The working copy of `dff-docs-manager`'s state (until 2026-12-26 `dff-builder-manager`, file
`MANAGER.md`, branch `state/dff-builder-manager`). It links to
the record on GitHub and does not replace it. **Only the newest state is
kept here.** Every earlier block is in this file's git history:
`git log -p origin/state/dff-builder-manager -- .claude/memory/MANAGER.md` (trimmed 2026-11-22 on the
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

**Saved:** 2026-12-26, about 14:30Z, session `a62663c6-2a49-41c7-9fd9-819be5ac9d53` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), started by dff-planner's reset of 2026-12-26. Not prepared: a save between two steps. It has not compacted since its clear. Ben typed `session-dispatch` in this chat on 2026-12-25; the word carried over that reset (the sender's id is dff-planner's under Peers, and the skill's file was read whole). **The next start line is the role file's line for the other lanes, with `docs` in all three places,** and no longer the one of `dff-builder-manager`. Current block: 51 lines, 7,025 bytes.

### Next (in order)

1. **The queue entries for #953 and #559** (both dff-etl-manager's, Ben's hands). If Ben pastes a run's output in this chat, it goes to dff-etl-manager word for word. An entry leaves the queue once its result is on the ticket. While Ben runs `--publish-manual` for #559, the main checkout stands on a data branch: no pull until it is back on `main`.
2. **#633 part 2,** when dff-planner's PR is open: one document review here, then Ben's merge word. #976 closes with it.
3. **After #996 merges** (etl lane): the lines of `GOAL-RUN.md` and `CLAUDE.md` on the Fantrax sign-in go stale (#996 issuecomment-8094156214). dff-planner proposes the text, this manager puts it in, on Ben's word.
4. **The general lane ends** (Ben, #884 issuecomment-8095387734). dff-planner weighs in first, then writes the role files and proposes the text of `GOAL-RUN.md`, `GOAL-RUN-MERGE.md` and `CLAUDE.md`; this manager opens the PR of that text (a document review, then Ben's merge word) and changes its own lines: `MEMORY.md:26`, and `MANAGER.md` leaves `main` for this file.
5. **This manager starts no `lane:general` ticket.** Until the shared jobs are placed it still does them, so that none is dropped: Ben's queue, the pull of the main checkout, the branch sweep, the full-test line.
6. **Nothing is ready** in `lane:docs`: #864 is Ben's, #633 waits for dff-planner, #151 is a map. The order of all work: #884 issuecomment-8046088876 and issuecomment-8070080540.

### Waiting

- **On Ben:** this manager raised no queue entry. The queue holds two, dff-etl-manager's actions for #953 and #559 (`Session:` `d1bf5948-9c27-42a0-811c-ba093a34b141`).
- **On dff-planner:** #633 part 2, with the lines on `RESUME.md` and `--delete-branch`; the four advisories of the review of PR #1000 (#633 issuecomment-8093710355); a new text for "Full test runs on the owner's PC", since the lock is in (#633 issuecomment-8094222690); who takes the jobs, files and 13 tickets of the general lane, and the old name out of every file (#884 issuecomment-8095387734; the label `waits:planner` is on).

### In flight

- Builders: none.
- Open PRs of this manager: none. The others belong elsewhere: #901 (app lane), #865 (draft, planner, #673), #827 (draft, #473, parked).
- Background tasks: none. No reviewer runs.

### The ground

- The main checkout is level with `main` at `20f4792` (PR #1003, etl lane); its `tests` run is dff-etl-manager's to read. PR #993 landed eight seconds before PR #1001, after this manager's last read: no breach, named on #620 (issuecomment-8094155800). `c295fc6`, `dac94cd`, `d94a0a7` and `25d6352` are green. **`etl-daily` of 2026-12-25 is red:** the `nflverse` Chain was held at the gsis re-key, and the other four Chains published (#719 issuecomment-8092445514; dff-etl-manager's, and PR #991 is its fix, #988). The run of 2026-12-26 was not looked for at this save.
- `session-rules` has a new step file, `references/day.md` (the end of the day and the morning), and `save.md` names `scripts/state_refs.py` for the accuracy pass: benjamininja/skills-plugins-hooks-agents#476. This chat has it from its next clear. The same holds for the `owner-queue` mod 0.20.0 (benjamininja/skills-plugins-hooks-agents#483): a start line from another session gives a role only when no running session holds it, and Ben's `/owner role` answers a refused one. The mod still knows this chat by its old branch. The tools checkouts are at `d899988` (benjamininja/skills-plugins-hooks-agents#480): before the next merge or dispatch, read `merge.md`, `lanes.md` and `session-dispatch` again from disk.
- Worktrees at the closeout of #620: merged and still there 0, open PR 3, locked 1, refused for another reason 4 (the state branches). Loose branches: 0.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, owner-led).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`).

### Reads and checks due

- **By 2027-01-18:** the go-word trial ends (low and haiku, not held). Each no-go dispatch of this manager gets a line on #746, below issuecomment-8070459777; the last is #984; #620 had his go.
- **At the first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974). No migration has merged since 2026-12-23.
- **At each closeout:** the branch sweep runs with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last run: 2026-12-26, a dry run after PR #1001, nothing to delete.
- **After a reset:** look at this manager's own queue entries and re-key them by hand; the mod may not have claimed the role (benjamininja/skills-plugins-hooks-agents#443).
- **A pull notice** for the shared rules comes from tools-builder-manager to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525).

### Decided since the last merged state PR (PR #971, 2026-12-25)

- PR #983 merged on Ben's word (PR #983 issuecomment-8070417717).
- PR #992 (#984) merged on Ben's word, 2026-12-26, as `32effcf`.
- PR #1000 (#633, the split of `GOAL-RUN.md`) merged on Ben's word, 2026-12-26, as `dac94cd`. The merge and save rules are in `GOAL-RUN-MERGE.md` now: read it before each merge, merge question or save.
- The merge wait stands, with no script for it (#884 issuecomment-8093189240).
- PR #1001 (#620, the shared re-proof lock) merged on Ben's word, 2026-12-26, as `25d6352` (PR #1001 issuecomment-8094024942); its builder is closed out, and the tools side has its note (benjamininja/skills-plugins-hooks-agents#212 issuecomment-8094222185).
- This session is `dff-docs-manager`, the general lane ends, and what no lane covers stays with dff-planner (Ben, 2026-12-26, #884 issuecomment-8095387734). It replaces his button answer of the same day, that the docs lane folds in.
