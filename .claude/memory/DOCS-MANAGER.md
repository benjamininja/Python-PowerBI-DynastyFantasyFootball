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

**Saved:** 2026-12-29, 15:00Z, session `8f003331-9254-4e08-a494-c46e896f4183`. **At work,** reset by dff-planner on 2026-12-29 (its app id is the one under Peers). Ben typed `session-dispatch` in this chat on 2026-12-29, and the word carries over that reset. Not compacted since the last clear. No background command runs, no edit is left half done, and no builder of this lane runs. The last accuracy pass: 2026-12-28, 22:39Z. The start line is the one in `.claude/agents/dff-lane-manager.md`, with `docs` in all three places.

### Next (in order)

0a. **#1147, the team name is a label, never a key.** Ben decided the key and the names on 2026-12-29 (#1147 issuecomment-8189596323; "Decided" in the body). dff-planner has the line for tier, lane, milestone and briefs. Left for this manager: the comment for SpunkyLlama, a Decision in the queue with its full text. On (a), post that text word for word on `hod-decision-engine` issue 5; on (b), as a new issue there; on (c), nothing. Then record the link on #1147 and take the entry out.
0c. **#1148, PR #1150** (the row "Windows" of `GOAL-RUN.md`): Ben answered (a), the document review found nothing, and the required checks are green at `7992417`. The merge word is a Decision in the queue. On (a): read Green and `main`'s newest `tests` run again, merge, close out the worktree `d1148-save-rule`, pull, and say on #1148 that the ticket stays open for dff-planner's PR (`CLAUDE.md`, `PLAN.md`, ADR-0001).
0b. **PR #865 (#673)** has to take `main` in, since it also touches the root `CLAUDE.md`; dff-planner's. #1140 is done for this manager: both PRs are merged and closed out, and it stays open for ADR-0008's line (#1140 issuecomment-8188915730).
1. **Board 2 and every milestone stay up to date: a standing duty of this manager** (Ben, 2026-12-27, #918 issuecomment-8122194835). At each start and each closeout: `board.py items` and `work_check.py --lanes --board` ("The ground"), then each open ticket's column, `Held:` line and blockers. Repair what needs no decision; milestone, tier, `held` on an open ticket, ticket texts and Ready go to dff-planner, on #918. **Ben's view is By Milestone, view 1, with the nesting on; do not ask him to switch it off** (#918 issuecomment-8122801525). Checked last on 2026-12-29, 14:50Z, at the start after the reset: no new drift, and every open ticket has its card, its `held` line and its blockers in order; #1147 has no lane and no milestone until its answers are in. Two points of the check before still stand for dff-planner, `held` on the closed #988 and the column of #1140 (#918 issuecomment-8188934022). The check before: 2026-12-28, 22:39Z, all open tickets, no card needs a move (#918 issuecomment-8166665835, dff-planner's answers in issuecomment-8166712218). #869 shows as `held-closed`, and its line is right: it holds until Ben's date, 2027-03-01. #237 has no kind label, as a standing record. Next: at the next closeout.
2. **The pull of the main checkout** is up to date: `7ca234e` (PR #1146), pulled 2026-12-29. Next: PR #1145 (#1126, app), then PR #1100 (#558, etl, from 2027-01-08). The pull is due at each merge of another lane, on its manager's line, which asks for a line back when a closeout waits for it.
3. **Pre-flight reads for the other lanes,** on Ben's answer (a) (#884 issuecomment-8124118994: his comment there says how a read is written, as a starting packet for a builder who starts cold: what holds, where to work, what to reuse, what differs, questions). Facts only; the brief stays dff-planner's.
   Every read asked for so far is answered, and none other is asked for now.
4. **The bylaws draft (#864)** holds all of Ben's answers: only 7 (#560), 14 (the theme), 15 and 16 (#1113) are left in part A (issuecomment-8126832893, edited 2026-12-28, 20:40Z). Also open: Fantrax's price for 2027-28, the hours of the night in 8.1, and part C, by 2027-03-01. This manager puts each answer, and the confirmed values of #1113, into the draft once it stands on the ticket. Nothing to do until then.
6. **#1133** (tier none, this manager writes it itself): the Fantrax sign-in lines of `GOAL-RUN.md` and `CLAUDE.md`, blocked by #996 (etl). Ben's question on the plain Never line goes with its merge word. It also settles F1 of PR #1141's review: whether a deny rule still holds the five script names (issuecomment-8188246298).
7. **#1131** is parked on Ben's word (`held`, issuecomment-8185703449): nothing to do. #237 has no open box. Ben was given the text to send his partner for PR #865 on 2026-12-27; no reply stands on that PR yet. The order of all work: #884 issuecomment-8046088876, issuecomment-8070080540 and issuecomment-8120512475.

### Waiting

- **On Ben,** two Decisions of this manager, `Session:` 8f003331-9254-4e08-a494-c46e896f4183: "May Claude post this comment about team names in SpunkyLlama's repository?" (#1147) and "May Claude merge PR #1150, one row of GOAL-RUN.md on when a builder saves its work?" (#1148).
  He dropped the report to GitHub on nested tickets: do not ask again (#918 issuecomment-8123225997).
- **dff-planner's entries in the queue file,** all with `Session:` 3f4d3381-d8a3-4b64-a5c3-8e867dac6acc: the Decision "May Claude correct four texts that tell a session to compact at 125K to 150K tokens?" (#1148), answered (a), which dff-planner records and takes out; and three Actions: "Ask the other commissioner which values were meant: five places where the bylaws and Fantrax differ" (#1113); "Take the three removed sources out of the published rookie rankings: two starts in one sitting" (#953); "Give the PC its database login back, then run the first count of the monthly load" (#1006).
- **On dff-planner:** F2 (#895 issuecomment-8185980544) and F4 (#884 issuecomment-8185980538) of the review of PR #1134; neither holds the merge. Its answers to the four points stand in #918 issuecomment-8166712218.

### In flight

- No builder of this lane runs.
- Open PRs: #1150 (#1148), this manager's. #865 (#673), dff-planner's. Of etl: #1100 (#558). Of app: #1145 (#1126).
- The main checkout is at `7ca234e`, with no change to a tracked file. Its untracked folder `shared/` holds Ben's two logo files for GM Desk's banner: leave them (#1065 issuecomment-8150816188). `storage-pg` on `7ca234e` still ran at the save; every other check there is green, and the merge is dff-etl-manager's.

### The ground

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

- **#564:** the first dispatch with the profile `research` is not seen yet; look whether its web tool works (#564 issuecomment-8125149551). Nothing else is left there for this manager.
- **By 2027-01-18:** the go-word trial ends (low and haiku, not held). Each no-go dispatch of this manager gets a line on #746, below issuecomment-8070459777; the last is #1119 (issuecomment-8165696095); #620 had his go.
- **At the first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974).
- **At each closeout:** the branch sweep runs with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last look: 2026-12-29, after PR #1144: no merged branch is left; three on GitHub stay, whose PRs were closed without a merge (#827, #563, #595). `closeout.py --apply` right after `claude stop` can refuse, because the lock leaves by itself in between: start again from a dry run.
- **dff-planner restarts itself during the day** (tools PR #608, `references/reset.md`): it clears its own chat and the `owner-queue` pane sends its start line. No manager sends that line; asked for it, this manager puts the two lines in Ben's queue as an Action, and takes the entry out once that chat is at work. When the claim leaves a planner's queue entry on its old id, this manager puts the new id in, after a look at `claude agents --json`.
- **A pull notice** for the shared rules comes from tools-builder-manager to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525). The last: tools PR #591 (`eca969e`), 2026-12-28, version 0.9.46, rule text and the reviewer's text only, so no line went to the other managers. New for this manager: the weekly usage is read before a dispatch (`get_usage`); no session checks out, runs or merges a pull request from outside a repository; the reviewer also goes through the ticket's done conditions. Tools PR #594 (`9ddcadc`), the same day, brings the `owner-queue` mod 0.24.1 and no rule text. The last pull: 2026-12-29, both checkouts at `5cf3665`, version 0.9.48: a planner's own restart, nothing for a running builder. The one before, `1c57047`, came with a stricter git guard (tools PR #529: a push and a switch to `main` go in two commands) and an optional number of heavy builders in Ben's list (tools PR #604).

### Decided since the last merged state PR (PR #971, 2026-12-25)

- PRs merged on Ben's word, 2026-12-25 and 2026-12-26: #983; #992 (#984) `32effcf`; #1000 (#633, the split of `GOAL-RUN.md`) `dac94cd`; #1001 (#620, the shared re-proof lock) `25d6352`; #1009 `7d771de` and #1007 `282857d` (the general lane ends, #884 issuecomment-8095985838); #1013 `3ffedc2` and #1010 `e520570` (no fallback, #884 issuecomment-8096578347); #1017 (#551's decision record) `14a34c4`; #1020 (the project notes move to `docs/reference/`) `b47f599`; #1023 (rule and public texts) `7d88b4c`; #1027 (ADR-0008 names the `contract_choices` Chain) `aa80c86`.
- The merge and save rules are in `GOAL-RUN-MERGE.md`: read it before each merge, merge question or save. The merge wait stands, with no script for it (#884 issuecomment-8093189240).
- This session is `dff-docs-manager` and the general lane ends (Ben, #884 issuecomment-8095387734). Docs takes all text and the shared jobs, etl the workflows and the project's setup (Ben, by button, #884 issuecomment-8095561403).
- The labels `lane:general` and `backlog` are deleted (Ben, #884 issuecomment-8097470079).
- The three questions of dugout-standard-docs-manager are answered (benjamininja/Dugout-Standard-App#230 issuecomment-8098497264).
- Ben, by button, 2026-12-26: the eight wait marks and the seven closes (#918 issuecomment-8098520069).
- Ben, by button, 2026-12-26: a kind label on every ticket, 185 set and read back (#884 issuecomment-8099023255); a `Replaced:` line on 79 closed tickets, written and read back (#884 issuecomment-8099354600).
- PRs merged on Ben's word: #1033 `b2e1fce` and #1034 `0839f74`, 2026-12-26; #1047 (#1029, the glossary's new name) `0395abc` and #1046 (#1042, the product pages) `2b6aa26`, 2026-12-27 (PR #1047 issuecomment-8120909235); #1048 (#1031, the test of the public texts, a step in `checks`) `9fcad55`, 2026-12-27 (PR #1048 issuecomment-8121564049); all three builders closed out. #1054 (Ben's builder rule for `drop_snapshot_column.py`) `5d60723`, 2026-12-27 (PR #1054 issuecomment-8122036628). #1063 (#1044, five project notes) `1506fd2`, 2026-12-27 (PR #1063 issuecomment-8123106640). #1071 (#564, the builders' web tool) `df9126f`, 2026-12-27 (PR #1071 issuecomment-8124549878). #1074 (#564, the same line for the profile `research`) `c323d48`, 2026-12-27 (PR #1074 issuecomment-8124920328). #1078 (#1069, `personas.md` names the Contracts page) `091d1d6`, 2026-12-27 (PR #1078 issuecomment-8125238317). #1085 (#1081, the review queue page in `personas.md`) `300020a`, 2026-12-27 (PR #1085 issuecomment-8127309756). #1096 (#1053, the five journey pages) `344abb0`, 2026-12-28 (PR #1096 issuecomment-8149682247). #1118 (#1116, the removed skill) `09de737`, 2026-12-28 (PR #1118 issuecomment-8163760316). #1127 (#1119, the roster columns) `020f07a`, 2026-12-28 (PR #1127 issuecomment-8165053544). #1134 (#633, the lane text and `CLAUDE.md` in any folder) `092966c`, 2026-12-29 (#633 issuecomment-8186108690). #1138 (#895, the folder sections of `CLAUDE.md`) `92efae2`, 2026-12-29 (PR #1138 issuecomment-8187346080). #1141 (#1140, part A) `1acd4e3`, 2026-12-29 (PR #1141 issuecomment-8188199174). #1144 (#1140, part B) `ae3b44f`, 2026-12-29 (PR #1144 issuecomment-8188514474).
- Ben, by button, 2026-12-26: #913's last four boxes (#913 issuecomment-8099674273); By result and Yours on board 2 (#918 issuecomment-8099696108).
