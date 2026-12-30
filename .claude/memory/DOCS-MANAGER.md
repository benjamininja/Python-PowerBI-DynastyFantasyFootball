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

**Saved:** 2026-12-30, 18:08Z, session `3b8e7c19-9481-4fc9-b0fd-900a9702c8da`. **Prepared for the night, a relaxed end** (Ben's word in dff-planner's chat, 18:03Z). **There is no work for this manager in the morning** but the pull after PR #1203. Ben typed `session-dispatch` in this chat on 2026-12-29; the word carried over dff-planner's resets of 2026-12-30, the last about 17:42Z (the sender's id is the one under Peers). Not compacted since the last clear. No background command runs, no edit is left half done, and no builder of this lane runs. **The accuracy pass was made on 2026-12-30, 18:08Z,** against the live tickets, PRs, queue file and board; not checked: whether Ben sent the text for PR #865 to his partner. The Current block: 51 lines, 7376 bytes; the read list's files with it, the queue file left out: about 37748 bytes. The start line is the one in `.claude/agents/dff-lane-manager.md`, with `docs` in all three places.

### Next (in order)

1. **The pull of the main checkout** stands at `9bb125a` (PR #1202). It is due at each merge of another lane, on its manager's line. Next: PR #1203 (etl), which waits for its review and Ben's merge word.
2. **#1200** stays open until the first new builder has the new name form (`dff-e`, `dff-a`, `dff-d`): look at each start and each pull, then say so there and close it. `e1106-refused-reason` keeps its old name rightly: it goes on in its old worktree.
3. **The board and the milestones** (Ben, #918 issuecomment-8122194835; his view stays as it is, issuecomment-8122801525): at each start and each closeout the two commands under "The ground", then each open ticket's column, `Held:` line and blockers. A wrong column or a mark on a closed ticket is repaired; the rest goes to dff-planner on #918. Last check 2026-12-30, 17:44Z: 304 of 304 cards read, nothing left to repair; read `totalCount` before trusting a clean result (issuecomment-8190144459). Known lines: #1135 stands in Ready on dff-planner's order; #869 shows as `held-closed` and its line is right until 2027-03-01; #237 is a standing record with no kind label.
4. **#1147** (etl, with Ben's go): at each start, look for a reply on `SpunkyLlama/hod-decision-engine` issue 5 on whether Fantrax keeps team ids at a renewal, and put its link there as a report. The repository answers "not found" since 2026-12-30 (#1147 issuecomment-8220100480), the last time at 17:43Z.
5. **#1133** (tier none, this manager writes it): the Fantrax sign-in lines of `GOAL-RUN.md` and `CLAUDE.md`. Blocked by #996 (etl). Its further points stand there: issuecomment-8188246298, issuecomment-8227617257 and issuecomment-8229069511, which settles the deny rule. Ben's question on the plain Never line goes with its merge word.
6. **#864, the bylaws draft** (issuecomment-8126832893): open are 7 (#560), 14, 15 and 16 (#1113), Fantrax's price for 2027-28, the hours of the night in 8.1, and part C. By 2027-03-01. This manager puts each answer in once it stands on the ticket.
7. **PR #865 (#673),** dff-planner's draft: it has to take `main` in. The steps stand in #673 issuecomment-8166665278.
8. **Held:** #1131, until a developer asks to join; #1163, until the work for 2027-03-01 is on `main`.

### Waiting

- **On Ben:** nothing of this manager.
- **Other sessions' entries in the queue file:** two Actions of dff-planner, on #1113 and #953, both under its live id `2eb28b5e-12a7-402f-9ecf-938144667cc2`. A new one on the monthly upload comes from dff-planner once #1204 is on `main`; until then nobody asks Ben for a file or an upload (#884 issuecomment-8229935036).

### In flight

- No builder of this lane runs, and no ticket of this lane is free to build.
- Open PRs: #1203 at `78cedd4` (#1106), etl, green and In Review; #865 (#673) at `19f8748`, a draft.
- `tests` on `main` at `9bb125a` is green. The main checkout has no change to a tracked file. Its untracked folder `shared/` holds Ben's two logo files for GM Desk's banner: leave them (#1065 issuecomment-8150816188).

### The ground

- **The board:** `python C:/source/Github/skills-plugins-hooks-agents/tools/board.py items benjamininja 2 --limit 1000 > <file>`, then `tools/work_check.py --lanes --board <file> benjamininja/Python-PowerBI-DynastyFantasyFootball`. The token can add a view and set a filter, not a grouping or columns (#918 issuecomment-8099696108).
- **`gh run list --branch main` can return an old slice:** before a merge, read the runs by the commit, `gh api repos/.../actions/runs?head_sha=<full sha>`.
- **`main` moves often while three managers merge:** a merge waits for a new `tests` run of 6 to 11 minutes; a background `gh run watch` on `main`'s newest run catches the gap. `storage-pg` once took 23 minutes and passed.
- **A dispatch held for memory** can pass a few minutes later: look at the free memory before a second try, and ask for no override first. The commit figure can peak at 98% and fall back within a minute.
- **This lane's shared jobs** stand in `GOAL-RUN.md`, "Lanes". The worktree of this state branch is the folder `state-manager`; the old branch `state/dff-builder-manager` holds only a pointer to this file.

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`), tools-docs-manager (`local_44738773-607b-4ac2-8ec2-96d91af60650`), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`).

### Reads and checks due

- **By 2027-01-18:** the go-word trial ends (low and haiku, not held). Each no-go dispatch of this manager gets a line on #746, below issuecomment-8070459777; the last is #1119.
- **At the first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974).
- **At each closeout:** the branch sweep, with no further word (Ben, #237 issuecomment-8037268806), after a look at what another lane's branch holds. Last look 2026-12-30: no merged branch is left; three stay, whose PRs were closed without a merge (#827, #563, #595). `closeout.py --apply` right after `claude stop` can refuse: start again from a dry run.
- **When dff-planner asks for a pre-flight read:** how it is written stands in #884 issuecomment-8124118994. None is asked for now.
- **When asked for a planner's start line:** its own restart is on hold (tools PR #647), so its two lines go in Ben's queue as an Action, which leaves once that chat is at work.
- **Before the next dispatch or closeout:** `session-dispatch` has new files since tools PR #658 (`dispatch.md`, `follow-up.md`, `closeout.md`, `closeout-script.md`), and a heavy start takes `-Heavy -Wait -Apply` in the background (tools PR #650). The weekly usage is read first.
- **A pull notice for the shared rules** comes to this manager alone; one that changes something under running builders goes to all three (#884 issuecomment-8034008525). The last, 2026-12-30: both tools checkouts at `d84bc29`, which a chat loads at its next clear.

### Decided since the last merged state PR (PR #971, 2026-12-25)

Nothing that an open ticket does not say itself.
