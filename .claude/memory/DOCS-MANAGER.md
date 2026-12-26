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

**Saved:** 2026-12-26, about 14:41Z, session `a62663c6-2a49-41c7-9fd9-819be5ac9d53` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), started by dff-planner's reset of 2026-12-26. **Prepared for its clear,** at the 300K alarm. It has not compacted since its clear. Ben typed `session-dispatch` in this chat on 2026-12-25; the word carried over that reset (the sender's id is dff-planner's under Peers, and the skill's file was read whole). **The next start line is the role file's line for the other lanes, with `docs` in all three places.** Its role file is `.claude/agents/dff-builder-manager.md` until PR B of Next 1 merges, and `dff-lane-manager.md` after. Current block: 50 lines, 6,850 bytes.

### Next (in order)

1. **PR A, the rule text of the three lanes: not started.** dff-planner's text is #884 issuecomment-8095561403, items 1 to 12; it takes items 3 to 6, the first part of 7, and 9 of issuecomment-8095395839 word for word. Files: `GOAL-RUN.md`, `GOAL-RUN-MERGE.md`, `CLAUDE.md`, `MEMORY.md`, and `MANAGER.md` leaves `main`. Make it in a new worktree from `origin/main`, not in the state branch's. Ben's answer behind it, "Docs and etl split it (Recommended)", was found in dff-planner's transcript on 2026-12-26. Then the proof named there, one document review (`references/code-review.md`), and **one merge question to Ben for both heads,** PR A and dff-planner's PR B (the role files, not open at this save). The question names what he decides with it: the plan gate's wording, the full-test line and the role file's new name. The two merge one right after the other; then tell dff-planner, whose labels wait for it.
2. **#633 part 2,** when dff-planner's PR is open: one document review here, then Ben's merge word. #976 closes with it.
3. **After #996 merges** (etl lane): the lines of `GOAL-RUN.md` and `CLAUDE.md` on the Fantrax sign-in go stale (#996 issuecomment-8094156214). dff-planner proposes the text, this manager puts it in, on Ben's word.
4. **Nothing is ready to dispatch** in `lane:docs`: #895 is medium and needs Ben's go, #814 is held, #237 has no open box, and the rest are Ben's, maps, or have no build tier. #633 is Next 2. The order of all work: #884 issuecomment-8046088876 and issuecomment-8070080540.

### Waiting

- **On Ben:** nothing. The queue is empty: the entries for #953 and #559 left it on 2026-12-26, since both steps will run from a GitHub button (#429 issuecomment-8095494122). dff-etl-manager sends new entries once #1005 is merged.
- **On dff-planner:** PR B (#884 issuecomment-8095561403); #633 part 2, with the lines on `RESUME.md` and `--delete-branch`, and advisory 4 of the review of PR #1000 (#633 issuecomment-8093710355).

### In flight

- Builders: none.
- Open PRs of this manager: none. The others belong elsewhere: #901 (app lane), #865 (draft, planner, #673), #827 (draft, #473, parked).
- Background tasks: none. No reviewer runs.

### The ground

- The main checkout is level with `main` at `20f4792` (PR #1003, etl lane); its `tests` run is dff-etl-manager's to read. `main` is green up to `25d6352`. **`etl-daily` of 2026-12-25 is red:** the `nflverse` Chain was held at the gsis re-key, and the other four Chains published (#719 issuecomment-8092445514; dff-etl-manager's, and PR #991 is its fix, #988). The run of 2026-12-26 was not looked for at this save.
- **This lane's shared jobs,** by Ben's answer (#884 issuecomment-8095561403): his queue, the pull of the main checkout, the branch sweep, and the text of `GOAL-RUN.md` and `GOAL-RUN-MERGE.md`. What no lane's row names goes to dff-planner.
- **The shared rules changed while this chat ran:** `references/day.md` is new and `save.md` names `scripts/state_refs.py` (benjamininja/skills-plugins-hooks-agents#476); `lanes.md` is new, and `merge.md` point 3 and `session-dispatch` changed (benjamininja/skills-plugins-hooks-agents#480); the `owner-queue` mod is 0.20.0 (benjamininja/skills-plugins-hooks-agents#483), where Ben's `/owner role` answers a start line that is refused. The next start loads them.
- The old state branch `state/dff-builder-manager` holds only a pointer to this file. The worktree of this state branch is the folder `state-manager`.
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
- This session is `dff-docs-manager` and the general lane ends (Ben, 2026-12-26, #884 issuecomment-8095387734). Docs takes all text and the shared jobs, etl the workflows and the project's setup (Ben, by button, #884 issuecomment-8095561403).
