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

**Saved:** 2026-12-28, 11:59Z, session `013ff755-e1b4-409d-8eb5-6efc57236b79`. **Prepared for a clear, at the size limit** (about 336,000 tokens). Reset by dff-planner this morning; not compacted since. Ben typed `session-dispatch` in this chat on 2026-12-27, and that word carried over the reset. No background command of this manager runs. The block: 61 lines, about 12590 bytes. The start line is the one in `.claude/agents/dff-lane-manager.md`, with `docs` in all three places and the stop text.

### Next (in order)

0. **PR #1096 (#1053, the five journey pages)** is re-proved Green at `fb33cfa` (PR #1096 issuecomment-8149490263) and waits for Ben's merge word, asked in the queue. On (a): read `main`'s newest `tests` run (it must be green), the PR's head and merge state again, merge squash with `--match-head-commit`, pull, look that #1053 is closed, then close out `d1053-journeys` with the dry run first, `claude rm`, the branch sweep and the board. On (b): the PR stays open and dff-planner is told. The three parked items are with dff-planner (#1053 issuecomment-8149490713).
1. **Board 2 and every milestone stay up to date: a standing duty of this manager** (Ben, 2026-12-27, #918 issuecomment-8122194835). At each start and each closeout: `board.py items` and `work_check.py --lanes --board` ("The ground"), then each open ticket's column, `Held:` line and blockers. Repair what needs no decision; milestone, tier, `held` on an open ticket, ticket texts and Ready go to dff-planner, on #918. **Ben's view is By Milestone, view 1, with the nesting on; do not ask him to switch it off** (#918 issuecomment-8122801525). Checked last on 2026-12-28, about 11:37Z: no card needs a move. #869 and #988 show as `held-closed`, and both lines are right: #869 holds until Ben's date, 2027-03-01, and #988 waits for a daily run. #1093 waits for dff-planner to set its lane and milestone. Next: at the next closeout.
2. **The pull of the main checkout** at each merge of another lane, on its manager's line; a line that asks for no reply gets none. Last pull: `602dd43` (PR #1094), 2026-12-28, about 11:55Z. Nothing waits for a pull.
3. **Pre-flight reads for the other lanes,** on Ben's answer (a) (#884 issuecomment-8124118994: his comment there says how a read is written, as a starting packet for a builder who starts cold: what holds, where to work, what to reuse, what differs, questions). Facts only; the brief stays dff-planner's.
   All four are posted and answered: #558 brief 5, #981, #964 (issuecomment-8127086178) and #980, the try. None is asked for now.
4. **The bylaws draft (#864)** stands corrected (#864 issuecomment-8126832893, edited 2026-12-28), with Ben's answer on the lotto draw in part B (issuecomment-8149388219). dff-planner takes the rest to Ben: the open detail of point 10 before 2027-01-07, everything else by 2027-03-01. Nothing for this manager until a correction comes back.
5. **A change of `GOAL-RUN.md`,** one PR of this manager, on Ben's word, **after #996 merges** (open, etl lane), so that Ben gets one question. The file is at 19,977 of 20,000 bytes, so it needs a trim: dff-planner's text for "Lanes" stands ready (#633 issuecomment-8123239582). It takes in: the docs row lets another lane's PR correct a note in `docs/reference/` that describes what it changes (F4 of PR #1020's review, issuecomment-8098489991); the path of `project-fantasy-football.md` and who reads first while the docs lane has no manager (#633 issuecomment-8098202454); the lines on the Fantrax sign-in, there and in `CLAUDE.md` (#996 issuecomment-8094156214; the planner proposes that text); `CONTEXT.md` in the docs row is `GLOSSARY.md` now (#1029 is merged); in `GOAL-RUN-MERGE.md`, the row of `checks` gains "and the front page and the contributor guide match the repository" (PR #1048 is merged; issuecomment-8120866038). #633 stays open for this alone (#633 issuecomment-8100279390).
6. **#895** waits for PR #865, which changes `CLAUDE.md`; then it needs Ben's go. Ben was given the text to send his partner for PR #865 on 2026-12-27; no reply stands on that PR yet. #237 has no open box. The order of all work: #884 issuecomment-8046088876, issuecomment-8070080540 and issuecomment-8120512475.

### Waiting

- **On Ben:** the Decision "Merge the five journey pages of GM Desk and the trade tool: PR 1096" (#1053), `Session:` 013ff755-e1b4-409d-8eb5-6efc57236b79. Not of this manager: dff-app-manager's Decision "May Claude install the test browser that the builders on this PC lack" (#964), `Session:` f5068173-e020-4f95-9a02-1eb44035e13e, also a button in its chat; it sends a line when he answers there, and the entry then leaves.
  He dropped the report to GitHub on nested tickets: do not ask again (#918 issuecomment-8123225997).
- **dff-planner's entries in the queue file,** `Session:` 766a98fd-b3cb-4c56-b935-07da71060da6: "Is a playoff team that holds a lotto ball in the draw for the draft order too" (#864); "Take the three removed sources out of the published rookie rankings: two starts in one sitting" (#953); "Look for an import of contracts in Fantrax's commissioner pages" (#1080), answered by Ben's comment and recorded (#1080 issuecomment-8127192875), so it leaves once he marks it done, with `--with-notes`; "Give the PC its database login back, then run the first count of the monthly load" (#1006).
- **On dff-planner:** the lane and the milestone of #1093; the three parked items of PR #1096 (#1053 issuecomment-8149490713).

### In flight

- `d1053-journeys`, #1053, tier medium, session `a630991d-12a6-4533-842d-070beb2be242`, branch `worktree-d1053-journeys`, PR #1096 at `fb33cfa`: its work is done and it is idle. It waits for the merge, then the closeout. It is the second builder on this branch; the first, `bdde15bc`, is stopped, and its row needs `claude rm` too, only after the script printed `removed`.
- Open PRs of this manager: none of its own; its builder's is #1096. Of dff-planner: #865 (#673). The others belong elsewhere: Next, 2, and #827 (draft, #473, parked).
- The main checkout is at `602dd43`, `main`'s newest commit at the save, and clean. `main`'s CI there: `pii-scan` green, `tests` still running at the save.

### The ground

- **`main` moves often while three managers merge:** a merge waits for a new `tests` run of 6 to 11 minutes. A background `gh run watch` on `main`'s newest run catches the gap. `storage-pg` took 23 minutes once on 2026-12-27 and passed: slow is not stuck.
- **Board 2 can be read** with `python C:/source/Github/skills-plugins-hooks-agents/tools/board.py items benjamininja 2 --limit 1000`; `tools/work_check.py --lanes --board <that output>` lists what drifted. Its token can add a view and set a filter, not a grouping or columns (#918 issuecomment-8099696108).
- The label `owner-led` is `human-led` now (#918 issuecomment-8099102277).
- **This lane's shared jobs** stand in `GOAL-RUN.md`, "Lanes": Ben's queue, the pull of the main checkout, the branch sweep, and the text of `GOAL-RUN.md` and `GOAL-RUN-MERGE.md`. What no lane's row names comes to this manager first: it drafts a proposal on the ticket, and dff-planner decides.
- The old state branch `state/dff-builder-manager` holds only a pointer to this file. The worktree of this state branch is the folder `state-manager`.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, `held`).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`).

### Reads and checks due

- **#564:** the first dispatch with the profile `research` is not seen yet; look whether its web tool works (#564 issuecomment-8125149551). Nothing else is left there for this manager.
- **By 2027-01-18:** the go-word trial ends (low and haiku, not held). Each no-go dispatch of this manager gets a line on #746, below issuecomment-8070459777; the last is #1081; #620 had his go.
- **At the first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974).
- **At each closeout:** the branch sweep runs with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last run: 2026-12-27, after PR #1085: one leftover branch of its builder deleted, nothing left. `--list`: open PR 1; locked 1; refused for another reason 5. `closeout.py --apply` right after `claude stop` can refuse, because the lock leaves by itself in between: start again from a dry run.
- **dff-planner's own restart is on hold** (tools PR #564, `references/reset.md`): no session sends a planner's start line, and Ben types the two lines. Asked for it, this manager puts the two lines in Ben's queue as an Action, and takes the entry out once that chat is at work. When the claim leaves a planner's queue entry on its old id, this manager puts the new id in, after a look at `claude agents --json`.
- **A pull notice** for the shared rules comes from tools-builder-manager to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525). The last: tools PR #578 (`e8bd51c`), 2026-12-27, session-rules 0.9.44: tickets are read by author, and a PR from outside a repository waits for Ben's word. This session loads it at its next clear. Read `references/day.md` again before Ben ends the day; the manager that writes the queue saves last.

### Decided since the last merged state PR (PR #971, 2026-12-25)

- PRs merged on Ben's word, 2026-12-25 and 2026-12-26: #983; #992 (#984) `32effcf`; #1000 (#633, the split of `GOAL-RUN.md`) `dac94cd`; #1001 (#620, the shared re-proof lock) `25d6352`; #1009 `7d771de` and #1007 `282857d` (the general lane ends, #884 issuecomment-8095985838); #1013 `3ffedc2` and #1010 `e520570` (no fallback, #884 issuecomment-8096578347); #1017 (#551's decision record) `14a34c4`; #1020 (the project notes move to `docs/reference/`) `b47f599`; #1023 (rule and public texts) `7d88b4c`; #1027 (ADR-0008 names the `contract_choices` Chain) `aa80c86`.
- The merge and save rules are in `GOAL-RUN-MERGE.md`: read it before each merge, merge question or save. The merge wait stands, with no script for it (#884 issuecomment-8093189240).
- This session is `dff-docs-manager` and the general lane ends (Ben, #884 issuecomment-8095387734). Docs takes all text and the shared jobs, etl the workflows and the project's setup (Ben, by button, #884 issuecomment-8095561403).
- The labels `lane:general` and `backlog` are deleted (Ben, #884 issuecomment-8097470079).
- The three questions of dugout-standard-docs-manager are answered (benjamininja/Dugout-Standard-App#230 issuecomment-8098497264).
- Ben, by button, 2026-12-26: the eight wait marks and the seven closes (#918 issuecomment-8098520069).
- Ben, by button, 2026-12-26: a kind label on every ticket, 185 set and read back (#884 issuecomment-8099023255); a `Replaced:` line on 79 closed tickets, written and read back (#884 issuecomment-8099354600).
- PRs merged on Ben's word: #1033 `b2e1fce` and #1034 `0839f74`, 2026-12-26; #1047 (#1029, the glossary's new name) `0395abc` and #1046 (#1042, the product pages) `2b6aa26`, 2026-12-27 (PR #1047 issuecomment-8120909235); #1048 (#1031, the test of the public texts, a step in `checks`) `9fcad55`, 2026-12-27 (PR #1048 issuecomment-8121564049); all three builders closed out. #1054 (Ben's builder rule for `drop_snapshot_column.py`) `5d60723`, 2026-12-27 (PR #1054 issuecomment-8122036628). #1063 (#1044, five project notes) `1506fd2`, 2026-12-27 (PR #1063 issuecomment-8123106640). #1071 (#564, the builders' web tool) `df9126f`, 2026-12-27 (PR #1071 issuecomment-8124549878). #1074 (#564, the same line for the profile `research`) `c323d48`, 2026-12-27 (PR #1074 issuecomment-8124920328). #1078 (#1069, `personas.md` names the Contracts page) `091d1d6`, 2026-12-27 (PR #1078 issuecomment-8125238317). #1085 (#1081, the review queue page in `personas.md`) `300020a`, 2026-12-27 (PR #1085 issuecomment-8127309756).
- Ben, by button, 2026-12-26: #913's last four boxes (#913 issuecomment-8099674273); By result and Yours on board 2 (#918 issuecomment-8099696108).
