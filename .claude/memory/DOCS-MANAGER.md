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
- **Closeout:** merge without `--delete-branch`: with it, `gh` removes the
  worktree before the script's checks (PR #1009, 2026-12-26). The plugin's
  `scripts/closeout.py`, a dry run and then `--apply`, removes the
  worktree and the branch. `claude rm <id>` comes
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

**Saved:** 2026-12-26, about 17:05Z, session `cb0dc988-0c58-41c9-bccd-8fa76506a6e2` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), started by Ben's clear and his start line. **Prepared for its clear,** past the 300K alarm (364K); it has not compacted since its clear. Ben typed `session-dispatch` in this chat on 2026-12-26. The owner-queue mod does not track this chat: the docs start line also went into dff-planner's chat at 15:30:57Z and took the claim, and the line typed here again after that did not take it back. The next start line claims it anew. The start line is the one in `.claude/agents/dff-lane-manager.md`, with `docs` in all three places and the stop text.

### Next (in order)

1. **PR #1020** (dff-planner's, #633 part 2; branch `docs/notes-to-reference`, worktree `p633-notes`): start its one document review and post the findings on the PR. It changes `CLAUDE.md` and two agent files. It merges after PR #1016 and on Ben's word at its head. #976 closes with #633.
2. **The review of all 100 open tickets** is done and stands on #918: the summary, with the order of Ben's decisions, is issuecomment-8098342292; parts A to E are issuecomment-8098307545, -8098341761, -8098308009, -8098332718 and -8098317756. Nothing is changed yet. Next: read the new shared rule on waits (benjamininja/skills-plugins-hooks-agents#506), then ask Ben by button, first the low tickets that wait with no mark (#403, #592, #954, #965, #966, #967, #988, #997), then the closes, then the rewrites. dff-planner makes the edits he approves. Ben also asked about the board itself: this token can't read board 2, and his picture shows 67 of 100 tickets by lane.
3. **Three questions of dugout-standard-docs-manager,** which says Ben wants its board to match this one: https://github.com/benjamininja/Dugout-Standard-App/issues/230#issuecomment-8098310687. Not read yet. The answer goes on that ticket, not by message.
4. **After #996 merges** (etl lane): the lines of `GOAL-RUN.md` and `CLAUDE.md` on the Fantrax sign-in go stale (#996 issuecomment-8094156214). dff-planner proposes the text, this manager puts it in, on Ben's word. `GOAL-RUN.md` is at 19,977 of 20,000 bytes, so an added line needs a trim with it.
5. **Nothing is ready to dispatch** in `lane:docs`. #895 waits for #633 and for the open PRs #901 and #865, which change `CLAUDE.md` too; then it needs Ben's go. #814 is held, #237 has no open box, and the rest are Ben's, maps, or have no build tier. The order of all work: #884 issuecomment-8046088876 and issuecomment-8070080540.

### Waiting

- **On Ben:** three Actions in the queue, none raised by this manager: "Start the pick owners step from the GitHub button" (#394) and "Start the three owner steps from the GitHub button" (#953, #559), both dff-etl-manager's, `Session:` `b5b3ccce-097f-46bc-bd13-7519e9139ccd`; "Give the PC its database login back, then run the first count of the monthly load" (#1006), dff-planner's, `Session:` `6c6f0622-83dd-4e26-ac40-92e791c5547a`.
- **On dff-planner:** advisory 4 of the review of PR #1000 (#633 issuecomment-8093710355); and the open wording (#884 issuecomment-8095985838, point 4).

### In flight

- Builders: none.
- Open PRs of this manager: none. The others belong elsewhere: #1020 (planner, above), #1016 (etl lane), #901 (app lane), #865 (draft, planner, #673), #827 (draft, #473, parked).
- Background tasks: none. No reviewer runs.

### The ground

- The main checkout is level with `main` at `4b6c848` (PR #1018). `main` is green up to `f61ae4c`; the `tests` run on `4b6c848` was queued at the last read. **`etl-daily` of 2026-12-25 is red:** the `nflverse` Chain was held at the gsis re-key, and the other four Chains published (#719 issuecomment-8092445514; dff-etl-manager's, and PR #991 is its fix, #988). The run of 2026-12-26 had not started at this save.
- **This lane's shared jobs** stand in `GOAL-RUN.md`, "Lanes": Ben's queue, the pull of the main checkout, the branch sweep, and the text of `GOAL-RUN.md` and `GOAL-RUN-MERGE.md`. What no lane's row names comes to this manager first: it drafts a proposal on the ticket, and dff-planner decides.
- **The shared rules, as loaded at this start:** `session-dispatch` 0.9.26 and 0.9.27 (benjamininja/skills-plugins-hooks-agents#489, benjamininja/skills-plugins-hooks-agents#490), and `dispatch.ps1 -Heavy` is no longer held by an idle heavy builder (benjamininja/skills-plugins-hooks-agents#500).
- The old state branch `state/dff-builder-manager` holds only a pointer to this file. The worktree of this state branch is the folder `state-manager`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, owner-led).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`).

### Reads and checks due

- **By 2027-01-18:** the go-word trial ends (low and haiku, not held). Each no-go dispatch of this manager gets a line on #746, below issuecomment-8070459777; the last is #984; #620 had his go.
- **At the first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974). No migration has merged since 2026-12-23.
- **At each closeout:** the branch sweep runs with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last run: 2026-12-26, a dry run after PR #1010's worktree was closed out, nothing to delete. The dry run after PR #1017 found nothing to delete either.
- **After a reset:** look at this manager's own queue entries and re-key them by hand; the mod may not have claimed the role (benjamininja/skills-plugins-hooks-agents#443).
- **A pull notice** for the shared rules comes from tools-builder-manager to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525).

### Decided since the last merged state PR (PR #971, 2026-12-25)

- PR #983 merged on Ben's word (PR #983 issuecomment-8070417717).
- PR #992 (#984) merged on Ben's word, 2026-12-26, as `32effcf`.
- PR #1000 (#633, the split of `GOAL-RUN.md`) merged on Ben's word, 2026-12-26, as `dac94cd`. The merge and save rules are in `GOAL-RUN-MERGE.md` now: read it before each merge, merge question or save.
- The merge wait stands, with no script for it (#884 issuecomment-8093189240).
- PR #1001 (#620, the shared re-proof lock) merged on Ben's word, 2026-12-26, as `25d6352` (PR #1001 issuecomment-8094024942); its builder is closed out, and the tools side has its note (benjamininja/skills-plugins-hooks-agents#212 issuecomment-8094222185).
- This session is `dff-docs-manager` and the general lane ends (Ben, 2026-12-26, #884 issuecomment-8095387734). Docs takes all text and the shared jobs, etl the workflows and the project's setup (Ben, by button, #884 issuecomment-8095561403).
- PR #1009 (rules) and PR #1007 (role files) merged on Ben's one word, 2026-12-26, as `7d771de` and `282857d`, with three wordings he accepted (#884 issuecomment-8095985838).
- PR #1013 (the bullet "No fallback") and PR #1010 (role files) merged on Ben's one word, 2026-12-26, as `3ffedc2` and `e520570`: what no lane covers goes to this manager first, which drafts a proposal, and dff-planner decides (#884 issuecomment-8096578347).
- PR #1017 (#551's decision record: the daily roster moves in shadow first, the Change Poll dropped) merged on Ben's word, 2026-12-26, as `14a34c4`, after the two fixes he asked for (PR #1017 issuecomment-8097202800 and issuecomment-8097318604). PR #1014 of the app lane merged seven seconds later: no breach.
- The labels `lane:general` and `backlog` are deleted (Ben, 2026-12-26, #884 issuecomment-8097470079).
