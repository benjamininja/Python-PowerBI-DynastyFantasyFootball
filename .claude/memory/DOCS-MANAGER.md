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

**Saved:** 2026-12-27, about 13:14Z, session `b0767ddc-938d-40b8-b597-de4f4b2cbc9a`. **Prepared for a clear,** at the 300K alarm; not compacted since its last clear. Ben typed `session-dispatch` in this chat on 2026-12-27. The last accuracy pass was 2026-12-26, about 18:36Z. Size: 55 lines, about 8318 bytes; the read list about 45853 bytes. Worktrees: open PR 2, locked 3 (running builders), refused for another reason 4 (the state branches); loose branches: none. The start line is the one in `.claude/agents/dff-lane-manager.md`, with `docs` in all three places and the stop text.

### Next (in order)

1. **PR #1048 (#1031) at `6b9cb39`.** F1 and F2 are repaired and read (PR #1048 issuecomment-8121158918). Left, in order: dff-planner's read of the workflow change (label `waits:planner`); the re-proof at the head, with `storage-pg` green; Ben's merge question, which says that `checks` also fails when the front page or the contributor guide no longer matches the repository, and asks for the closeout of `d1031-public-texts` too. After the merge: one line to dff-etl-manager, which leaves `tests.yml` alone until then.
2. **PR #1049 (dff-planner's text PR):** the document review is done, its five advisories are answered, head `8810a23` (PR #1049 issuecomment-8121064469). dff-planner asks Ben the merge question and merges it; nothing is left here unless it asks.
3. **#1044 (medium, the stale notes) goes after #521 and #789.** Ben's go for it is given (#884 issuecomment-8120330517).
4. **A change of `GOAL-RUN.md`,** one PR of this manager, on Ben's word, **after #996 merges** (open, etl lane), so that Ben gets one question. The file is at 19,977 of 20,000 bytes, so it needs a trim. It takes in: the docs row lets another lane's PR correct a note in `docs/reference/` that describes what it changes (F4 of PR #1020's review, issuecomment-8098489991); the path of `project-fantasy-football.md` and who reads first while the docs lane has no manager (#633 issuecomment-8098202454); the lines on the Fantrax sign-in, there and in `CLAUDE.md` (#996 issuecomment-8094156214; the planner proposes that text); `CONTEXT.md` in the docs row is `GLOSSARY.md` now (#1029 is merged); in `GOAL-RUN-MERGE.md`, the row of `checks` gains "and the front page and the contributor guide match the repository" once PR #1048 is merged (issuecomment-8120866038). #633 stays open for this alone (#633 issuecomment-8100279390).
5. **#895** waits for the open PRs #901, #1049 and #865, which all change `CLAUDE.md`; then it needs Ben's go. #237 has no open box. The order of all work: #884 issuecomment-8046088876, issuecomment-8070080540 and issuecomment-8120512475.

### Waiting

- **On Ben:** no entry of this manager. In the queue, one of another: the Action "Give the PC its database login back, then run the first count of the monthly load" (#1006, dff-planner, whose take-over keeps its `Session:` line current).
- **On dff-planner:** the read of PR #1048 (`waits:planner`); whether a commissioner may stop a trade, and the journeys' ticket (#1042 issuecomment-8121139601); the new glossary name in `.claude/agents/cap-ledger-auditor.md` and `.claude/memory/MEMORY.md`. Its second text PR is not written yet (#884 issuecomment-8120374810); it comes to this manager for its document review.

### In flight

- Builder: `d1031-public-texts` (#1031, medium, `venv: light`, no profile), session `09ab6b27-def9-498d-a992-73f1e1a25d17`, PR #1048 at `6b9cb39`; its message that the PR is green may come while this session is prepared.
- Open PRs of this manager: none. Of dff-planner: #1049 and #865 (draft, #673). The others belong elsewhere: #1036 (etl lane), #901 (app lane), #827 (draft, #473, parked).
- Background tasks: none. No reviewer runs.
- `main` is `2b6aa26` (PR #1046), and the main checkout is pulled to it; its `tests` run still went on at the save. `migrate` is green on `0395abc`.

### The ground

- **`main` moves often while three managers merge:** a merge waits for a new `tests` run of 6 to 11 minutes. A background `gh run watch` on `main`'s newest run catches the gap.
- **Board 2 can be read** with `python C:/source/Github/skills-plugins-hooks-agents/tools/board.py items benjamininja 2 --limit 1000`; `tools/work_check.py --lanes --board <that output>` lists what drifted. Its token can add a view and set a filter, not a grouping or columns (#918 issuecomment-8099696108).
- The label `owner-led` is `human-led` now (#918 issuecomment-8099102277).
- **This lane's shared jobs** stand in `GOAL-RUN.md`, "Lanes": Ben's queue, the pull of the main checkout, the branch sweep, and the text of `GOAL-RUN.md` and `GOAL-RUN-MERGE.md`. What no lane's row names comes to this manager first: it drafts a proposal on the ticket, and dff-planner decides.
- The old state branch `state/dff-builder-manager` holds only a pointer to this file. The worktree of this state branch is the folder `state-manager`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, `held`).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`).

### Reads and checks due

- **By 2027-01-18:** the go-word trial ends (low and haiku, not held). Each no-go dispatch of this manager gets a line on #746, below issuecomment-8070459777; the last is #984; #620 had his go.
- **At the first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974).
- **At each closeout:** the branch sweep runs with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last run: 2026-12-27, after PR #1046: nothing to delete.
- **A pull notice** for the shared rules comes from tools-builder-manager to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525).

### Decided since the last merged state PR (PR #971, 2026-12-25)

- PRs merged on Ben's word, 2026-12-25 and 2026-12-26: #983; #992 (#984) `32effcf`; #1000 (#633, the split of `GOAL-RUN.md`) `dac94cd`; #1001 (#620, the shared re-proof lock) `25d6352`; #1009 `7d771de` and #1007 `282857d` (the general lane ends, #884 issuecomment-8095985838); #1013 `3ffedc2` and #1010 `e520570` (no fallback, #884 issuecomment-8096578347); #1017 (#551's decision record) `14a34c4`; #1020 (the project notes move to `docs/reference/`) `b47f599`; #1023 (rule and public texts) `7d88b4c`; #1027 (ADR-0008 names the `contract_choices` Chain) `aa80c86`.
- The merge and save rules are in `GOAL-RUN-MERGE.md`: read it before each merge, merge question or save. The merge wait stands, with no script for it (#884 issuecomment-8093189240).
- This session is `dff-docs-manager` and the general lane ends (Ben, #884 issuecomment-8095387734). Docs takes all text and the shared jobs, etl the workflows and the project's setup (Ben, by button, #884 issuecomment-8095561403).
- The labels `lane:general` and `backlog` are deleted (Ben, #884 issuecomment-8097470079).
- The three questions of dugout-standard-docs-manager are answered (benjamininja/Dugout-Standard-App#230 issuecomment-8098497264).
- Ben, by button, 2026-12-26: the eight wait marks and the seven closes (#918 issuecomment-8098520069).
- Ben, by button, 2026-12-26: a kind label on every ticket, 185 set and read back (#884 issuecomment-8099023255); a `Replaced:` line on 79 closed tickets, written and read back (#884 issuecomment-8099354600).
- PRs merged on Ben's word: #1033 `b2e1fce` and #1034 `0839f74`, 2026-12-26; #1047 (#1029, the glossary's new name) `0395abc` and #1046 (#1042, the product pages) `2b6aa26`, 2026-12-27 (PR #1047 issuecomment-8120909235), both builders closed out.
- Ben, by button, 2026-12-26: #913's last four boxes (#913 issuecomment-8099674273); By result and Yours on board 2 (#918 issuecomment-8099696108).
