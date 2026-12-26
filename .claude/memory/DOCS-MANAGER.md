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

**Saved:** 2026-12-26, about 17:20Z, session `b7e1d991-985e-4913-8220-04a4139b8ffb` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`). **Prepared for its clear,** past the 300K alarm (303K); it has not compacted since its last clear. Ben typed `session-dispatch` in this chat on 2026-12-26. The start line is the one in `.claude/agents/dff-lane-manager.md`, with `docs` in all three places and the stop text.

### Next (in order)

1. **Merge PR #1020, then PR #1023** (dff-planner's, #633 part 2; worktrees `p633-notes` and `p633-rules`). Ben's word is given for `d178e85` and `9931531` (PR #1020 issuecomment-8098788643, PR #1023 issuecomment-8098788653); both are reviewed, and the commits made after the reviews are read. At this save `storage-pg` on PR #1020 and the `tests` run of `main` at `ab1cc4f` were running. Each merge waits for its own Green and for `main`'s newest `tests` run. After #1020: one line on that PR for dff-etl-manager's turn on `docs/data_model.yml` (PR #1020 issuecomment-8098698352), the pull, the closeout. After #1023: #976 is closed by it; look at #633; the pull, the closeout, the branch sweep. A changed head needs Ben's word again.
2. **PR #1027** (dff-planner's, one paragraph in ADR-0008; worktree `p962-adr`): reviewed at `464c976`, no blocking finding, one advisory (issuecomment-8098733832). When dff-planner has said on the PR whether it takes it, ask Ben the merge question at the head that stands then, by button.
3. **A kind label on every ticket** (Ben, by button: "Kinds now, list first (Recommended)", #884 issuecomment-8098776221; the ask is issuecomment-8098700020). a) When dff-planner has judged the four doubtful points on #884, set the labels on the 188 tickets that have none, by the table there, eight per GraphQL call and two calls at a time, and read them back. b) Read the 311 closed tickets (about 1.2 MB with the last two comments) with subagents for a rule or a figure that was replaced later and does not say so; check each hit; bring Ben the list. No `Replaced:` line is written before he has seen it.
4. **A change of `GOAL-RUN.md`,** one PR of this manager, on Ben's word, after PR #1020. The file is at 19,977 of 20,000 bytes, so it needs a trim. It takes in: the docs row lets another lane's PR correct a note in `docs/reference/` that describes what it changes (F4 of PR #1020's review); the new path of `project-fantasy-football.md` and who reads first while the docs lane has no manager (#633 issuecomment-8098202454); after #996 merges, the lines on the Fantrax sign-in, there and in `CLAUDE.md` (#996 issuecomment-8094156214; the planner proposes that text).
5. **The review of the open tickets** (#918; the summary is issuecomment-8098342292). Ben answered points 1 and 2: mark all eight, close all seven (issuecomment-8098520069); dff-planner has the message and makes the edits. Next: read the marks and closes back once the planner says they are done. Then #913's boxes (point 4), as one list for Ben by button.
6. **Nothing is ready to dispatch** in `lane:docs`. #895 waits for #633 and for the open PRs #901 and #865, which change `CLAUDE.md` too; then it needs Ben's go. #814 closes (above), #237 has no open box, and the rest are Ben's, maps, or have no build tier. The order of all work: #884 issuecomment-8046088876 and issuecomment-8070080540.

### Waiting

- **On Ben:** three Actions in the queue, none raised by this manager: "Start the pick owners step from the GitHub button" (#394) and "Start the three owner steps from the GitHub button" (#953, #559), both dff-etl-manager's, `Session:` `ae88db73-cc8f-4a01-b3c8-c2d4fd02e560`; "Give the PC its database login back, then run the first count of the monthly load" (#1006), dff-planner's, `Session:` `6c6f0622-83dd-4e26-ac40-92e791c5547a`. All three wait for the end of the day's Daily Run, which finished green on 2026-12-26 by 17:05Z.
- **On dff-planner:** its line on PR #1027 (Next 2), the four points on #884 (Next 3), the edits of Next 5; advisory 4 of the review of PR #1000 (#633 issuecomment-8093710355); and the open wording (#884 issuecomment-8095985838, point 4).

### In flight

- Builders: none.
- Open PRs of this manager: none. Of dff-planner: #1020 `d178e85` (waits for `storage-pg`), #1023 `9931531` (after #1020), #1027 `464c976` (Next 2), #865 (draft, #673). The others belong elsewhere: #1022 and #1026 (etl lane; #1026 is a manual data PR), #901 (app lane), #827 (draft, #473, parked).
- Background tasks: none. No reviewer runs.

### The ground

- The main checkout is at `45b6c50`; `main` is at `ab1cc4f` (PR #1016), so a pull is due. `main` is green up to `45b6c50`. `etl-daily` of 2026-12-26 is green.
- **Board 2 can be read** with `python C:/source/Github/skills-plugins-hooks-agents/tools/board.py items benjamininja 2 --limit 1000`; `tools/work_check.py --lanes --board <that output>` lists what drifted. On 2026-12-26 all 101 open tickets stood on it, none in Ready.
- **Coming from the tools side:** `owner-led` becomes `human-led` in all three projects; each planner renames its own (benjamininja/skills-plugins-hooks-agents#487 issuecomment-8098300810).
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
- The three questions of dugout-standard-docs-manager are answered (benjamininja/Dugout-Standard-App#230 issuecomment-8098497264).
- Ben, by button, 2026-12-26: mark the eight waiting tickets, close the seven finished ones (#918 issuecomment-8098520069).
- Ben, by button, 2026-12-26: merge PR #1020 at `d178e85`, then PR #1023 at `9931531` (Next 1); the kind labels now, and the list of `Replaced:` lines before any is written (Next 3).
