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

**Saved:** 2026-12-30, 18:02Z, session `3b8e7c19-9481-4fc9-b0fd-900a9702c8da`. **At work, not prepared;** the start-up reads and the board check are done, and what is left is the standing jobs: the pull after PR #1203, Ben's queue, and #1200 (0z). Ben typed `session-dispatch` in this chat on 2026-12-29; the word carried over dff-planner's resets of 2026-12-30, the last about 17:42Z (the sender's id is the one under Peers). Not compacted since the last clear. No background command runs, no edit is left half done, and no builder of this lane runs. The last accuracy pass was made on 2026-12-29, 16:37Z. The start line is the one in `.claude/agents/dff-lane-manager.md`, with `docs` in all three places.

### Next (in order)

0z. **#1200 stays open until the first new builder has the new form** (`dff-e`, `dff-a` or `dff-d`; PR #1201, `4bf7582`): look for it at each start and each pull, then say so there and close it. `e1106-refused-reason` is no breach: its first start was at 17:26Z, a minute after the merge, and the fresh one goes on in the old worktree. The card stands in In Progress since 2026-12-30.
0a. **#1147, the team name is a label, never a key.** Decided by Ben on 2026-12-29 (issuecomment-8189596323); it is of the etl lane now, tier medium, with Ben's go (issuecomment-8227578716). Left for this manager: at each start, look for a reply on `hod-decision-engine` issue 5 on whether Fantrax keeps team ids at a renewal, and put its link on #1147 for dff-planner, as a report and no instruction. On 2026-12-30 GitHub answered "not found" for that whole repository with Ben's login, at two starts (#1147 issuecomment-8220100480), and it is not among that account's public repositories; the same at the three later starts, the last at 17:43Z (the owner of it is `SpunkyLlama`): try again at the next start.
0b. **PR #865 (#673)** has to take `main` in, since it also touches the root `CLAUDE.md`; dff-planner's. 
1. **Board 2 and every milestone stay up to date: a standing duty of this manager** (Ben, 2026-12-27, #918 issuecomment-8122194835). At each start and each closeout: `board.py items` and `work_check.py --lanes --board` ("The ground"), then each open ticket's column, `Held:` line and blockers. Repair what needs no decision; milestone, tier, `held` on an open ticket, ticket texts and Ready go to dff-planner, on #918. **Ben's view is By Milestone, view 1, with the nesting on; do not ask him to switch it off** (#918 issuecomment-8122801525). Two cards for dff-planner: #918 issuecomment-8223537037. Checked last on 2026-12-30, 17:44Z: 304 cards read of 304, every open ticket has one, every closed one that has a card is in Done. Look at `totalCount` before trusting a clean result (#918 issuecomment-8190144459). `held` is off #1154, which is closed. Known lines: #1135 stands in Ready while #1125 blocks it, as dff-planner's order intends; #869 shows as `held-closed` and its line is right until 2027-03-01; #237 is a standing record with no kind label.
2. **The pull of the main checkout** is up to date: `9bb125a` (PR #1202, etl), pulled 2026-12-30. Next: #1203 (etl). The pull is due at each merge of another lane, on its manager's line, which asks for a line back when a closeout waits for it.
3. **Pre-flight reads for the other lanes,** on Ben's answer (a) (#884 issuecomment-8124118994: his comment there says how a read is written, as a starting packet for a builder who starts cold: what holds, where to work, what to reuse, what differs, questions). Facts only; the brief stays dff-planner's.
   Every read asked for so far is answered, and none other is asked for now.
4. **The bylaws draft (#864)** holds all of Ben's answers: only 7 (#560), 14 (the theme), 15 and 16 (#1113) are left in part A (issuecomment-8126832893, edited 2026-12-28, 20:40Z). Also open: Fantrax's price for 2027-28, the hours of the night in 8.1, and part C, by 2027-03-01. This manager puts each answer, and the confirmed values of #1113, into the draft once it stands on the ticket. Nothing to do until then.
6. **#1133** (tier none, this manager writes it itself): the Fantrax sign-in lines of `GOAL-RUN.md` and `CLAUDE.md`, blocked by #996 (etl); one more line for it: issuecomment-8227617257. Ben's question on the plain Never line goes with its merge word. It also settles whether a deny rule still holds the five script names (PR #1141 issuecomment-8188246298).
7. **#1131** is parked on Ben's word (`held`, issuecomment-8185703449): nothing to do. #237 has no open box. Ben was given the text to send his partner for PR #865 on 2026-12-27; no reply stands on that PR yet. The order of all work: #884 issuecomment-8046088876, issuecomment-8070080540 and issuecomment-8120512475.

### Waiting

- **On Ben:** nothing of this manager.
  He dropped the report to GitHub on nested tickets: do not ask again (#918 issuecomment-8123225997).
- **Other sessions' entries in the queue file,** each with its own live id: two Actions of dff-planner, on #1113 and #953. The desktop icon's entry (#1182) and the one on #1006 left on 2026-12-30: Ben said that the trade file holds all trades, not completed ones only. dff-planner writes the new plan on #1006 and brings a new entry; #1182 stays open.

### In flight

- No builder of this lane runs, and no ticket of this lane is free to build: #1133 waits for #996, #1131 and #1163 are `held`.
- Open PRs: #1203 at `78cedd4` (#1106), etl; #865 (#673) at `19f8748`, dff-planner's, a draft.
- The main checkout is at `9bb125a`, with no change to a tracked file. Its untracked folder `shared/` holds Ben's two logo files for GM Desk's banner: leave them (#1065 issuecomment-8150816188). `tests` on `795b496` is green; the run on `9bb125a` was in progress at 17:56Z; it is dff-etl-manager's merge.

### The ground

- **`gh run list --branch main` can return an old slice** (2026-12-30, 15:09Z: runs of 2026-12-24 and 2026-12-25 only): before a merge, read the runs by the commit, `gh api repos/.../actions/runs?head_sha=<full sha>`.
- **A dispatch held for memory** passed a few minutes later by itself, from 6,499 to 8,465 MB: look at the free memory before a second try, and ask for no override first (2026-12-28). The commit figure can peak at 98% and fall back within a minute, when Windows enlarges its page file (2026-12-29).
- **`main` moves often while three managers merge:** a merge waits for a new `tests` run of 6 to 11 minutes. A background `gh run watch` on `main`'s newest run catches the gap. `storage-pg` took 23 minutes once on 2026-12-27 and passed: slow is not stuck.
- **Board 2 can be read** with `python C:/source/Github/skills-plugins-hooks-agents/tools/board.py items benjamininja 2 --limit 1000`; `tools/work_check.py --lanes --board <that output>` lists what drifted. Its token can add a view and set a filter, not a grouping or columns (#918 issuecomment-8099696108).
- The label `owner-led` is `human-led` now (#918 issuecomment-8099102277).
- **This lane's shared jobs** stand in `GOAL-RUN.md`, "Lanes": Ben's queue, the pull of the main checkout, the branch sweep, and the text of `GOAL-RUN.md` and `GOAL-RUN-MERGE.md`. What no lane's row names comes to this manager first: it drafts a proposal on the ticket, and dff-planner decides.
- The old state branch `state/dff-builder-manager` holds only a pointer to this file. The worktree of this state branch is the folder `state-manager`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, `held`).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`), tools-docs-manager (`local_44738773-607b-4ac2-8ec2-96d91af60650`), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`).

### Reads and checks due

- **By 2027-01-18:** the go-word trial ends (low and haiku, not held). Each no-go dispatch of this manager gets a line on #746, below issuecomment-8070459777; the last is #1119 (issuecomment-8165696095); #620 had his go.
- **At the first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974).
- **At each closeout:** the branch sweep runs with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last look: 2026-12-30, after PR #1201: no merged branch is left; three on GitHub stay, whose PRs were closed without a merge (#827, #563, #595). `closeout.py --apply` right after `claude stop` can refuse, because the lock leaves by itself in between: start again from a dry run.
- **dff-planner's own restart is on hold** (tools PR #647): Ben types its lines. Asked for a planner's start line, this manager puts the two lines in Ben's queue as an Action, and takes the entry out once that chat is at work. When the claim leaves a planner's queue entry on its old id, this manager puts the new id in, after a look at `claude agents --json`.
- **A pull notice** for the shared rules comes from tools-builder-manager to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525). The last notice, 2026-12-30: both checkouts go to `b514f9c`. **A heavy start is made with `-Heavy -Wait -Apply`, in the background, and takes its place in one line for all projects** (tools PR #650): read `references/dispatch.md` of `session-dispatch` again before the next one. The owner-queue mod goes to 0.26.0 (tools PR #654), which a chat loads after its next clear; this chat's is due now. A push and a switch to `main` go in two commands (tools PR #529). Before a dispatch the weekly usage is read (`get_usage`).

### Decided since the last merged state PR (PR #971, 2026-12-25)

Nothing is left that an open ticket leans on without its own record: each merge word and each go stands on its PR or ticket, and the older lines are in this file's history (`f2937ee`).
