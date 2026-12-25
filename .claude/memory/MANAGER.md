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

## Current

**Saved:** 2026-12-25, about 14:00Z, session `8cbc9abb-d31c-4441-b5aa-1c81a4b0db34` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), prepared for its clear, past 300,000 tokens. It has not compacted since its clear. Ben typed `session-dispatch` in it on 2026-12-25, at about 12:45Z. Current block: 62 lines, about 9,800 bytes. Read list: about 57,000 bytes, without the resolutions of #164 and #166. To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep.

### Next (in order)

1. **PR #948, the trim of `GOAL-RUN.md`: reviewed, green, waits for dff-planner and then for Ben's merge word** (Refs #633; head `6df7998`, branch `docs/goal-run-trim`). Its review round is over: the one blocking finding is fixed and accepted (PR #948 issuecomment-8067867534). **Next action, in this order:**
   - Read dff-planner's word on two points, asked on 2026-12-25 at about 13:42Z: the clause "except `reproof.py` (below)" in the closed list, and the new file `schema-change-checks.md` standing in `.claude/memory/`, not in `docs/reference/`. If the message was lost, ask again. A changed word is one more commit in the worktree `goal-run-trim`.
   - Ask Ben for the merge word by button, at the PR's head. The question tells him three things: the new file's place differs from the plan he read (in `docs/reference/` a contributor could change these rules without his word); the file is still 4,603 bytes over its budget of 20,000, and a further cut would take rule text in force; the saving is about 2,000 tokens a start, not the 3,000 the first button said.
   - After the merge its worktree and branch go on the same word, by `closeout.py`.
2. **PR #956, dff-planner's two role files: one blocking finding is open** (Refs #633; head `6942b97` when reviewed). F1: the merge line excepts a `state/` branch and leaves out "or its worktree" (PR #956 issuecomment-8067678370). **Next action:** when dff-planner has answered on the PR, start a fresh reviewer that re-checks F1 only, then rule and post the record. It merges **after** PR #948. Claude proposed to dff-planner one question to Ben for both PRs, in this manager's chat; its answer decides who asks.
3. **#633 part 3, the end of `RESUME.md`.** The file on this branch holds only facts that wait for a home; the inventory is #633 issuecomment-8043960992. Fact 3 (auto-merge) gets its home with PR #948. **Next action,** once PR #948 and PR #956 have merged: the plan to Ben by button, then one PR that moves the facts, removes the file and corrects each line that names it (search again: PR #948 moves the lines of `GOAL-RUN.md`). Ben's word merges it.
   - Part 2 of #633, the six notes that are left, is the planner's own PR and is not open yet. It takes F12, F15, F16 and F17 of an older review with it (#633 issuecomment-8040336136), and `MEMORY.md`, line 24 (#633 issuecomment-8067591176). #895 follows it (backlog, so it needs Ben's word).
4. **Nothing else** in `lane:general` or `lane:docs` is ready: #895 and #620 are backlog, #814 is held, the rest are owner-led or have no build tier (read 2026-12-25, 12:47Z). #237, the standing cleanup ticket, has no open box.
5. **Lanes** (#884): dff-etl-manager and dff-app-manager are running, with builders out. This manager takes `lane:general` and `lane:docs` only. The order of all work: #884 issuecomment-8046088876.
6. **`CLAUDE.md` line 133 and `CONTRIBUTING.md` lines 109 and 172 still name `--delete-branch`,** against the merge line under Reads: the planner's PR.
7. **The next state PR,** at a check-in with Ben, carries this file and the short `RESUME.md`. **It waits until PR #948 has merged:** before that, lines 4 and 17 of `GOAL-RUN.md` on `main` send work to the standing rules of `RESUME.md`, which are cut here. GitHub deletes this branch at its merge: take `main` in and push it again right after.

### Waiting

- **On Ben:** the clear. The owner's queue holds no entry. The merge word for PR #948 is not asked yet (item 1).
- **On dff-planner:** the two points on PR #948 (item 1); its answer to F1 on PR #956 (item 2); part 2 of #633; a ruling on facts 4, 6 and 8 of `RESUME.md`; the `--delete-branch` lines (item 6); whether the light review's list in the `mrp-dff-code-review` skill names the new file (F3, PR #948 issuecomment-8067773637).
- **On a builder:** nothing.

### In flight

- Builders: none of this manager's.
- Open PRs: #948 (item 1) and, to review and rule, #956 (item 2). None of the others is this manager's: #901 (app lane); #928 and #938 (etl lane); #865 (draft, planner, #673); #827 (draft, #473, parked, etl lane); #563 (#556, backlog, app lane). The lanes open and merge more through the day.
- Background tasks: none. All three reviewers have ended.

### The ground

- `main` was at `556d15a` at 13:46Z, with its `tests` run not finished; `4f47899` before it is green. The main checkout is level with `4f47899`, so it needs a pull. `etl-daily` was green on each day from 2026-12-21 to 2026-12-24; the run of 2026-12-25 had not started at 12:57Z. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- The workflows and the main checkout's `.venv` are on Python 3.15 and install from the lock. In a light environment a notebook runs with `-m nbconvert`; `-m jupyter nbconvert` fails there.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, owner-led).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`; its queue id stands in its own state file), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`, queue id `b94b0d2b-328a-40c9-8147-dd8d383e3671`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`), and by name dugout-standard-builder-manager, dugout-standard-app-manager and dugout-standard-docs-manager. A clear changes a queue id, never a `local_` id.

### Reads and checks due

- **Every hand-over of this manager gives Ben four lines to type,** each in its own code block, beside the one line to dff-planner: `/clear`, the full path of this file on the PC, the start line with the stop text, the `session-dispatch` command (Ben, by button, 2026-12-24; benjamininja/skills-plugins-hooks-agents#417 issuecomment-8039383263). The start line is also written to the owner-queue mod's `start-lines` folder, under the session's id, as the mod's note at the start asks.
- **Merge without `--delete-branch`** (benjamininja/skills-plugins-hooks-agents#445): with it, `gh` also removes the worktree that holds the PR's branch, past `closeout.py`'s checks. GitHub deletes the head branch at a merge by itself.
- **The branch sweep** (`closeout.py --branches`, a dry run, then `--apply`) runs at every closeout with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last run: #237 issuecomment-8044309742.
- **The first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974). No migration has merged since 2026-12-23.
- tools-builder-manager's notices before a pull that changes shared rules come to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525).
- **The no-go dispatches of the second trial,** for the planner's count on #746 by 2027-01-18: #859, #604 (PR #881), #878 (PR #883), #637 (PR #891), #408 (PR #892), #589 (PR #893), #568 (PR #894) and #633 part 1 (PR #933). All are merged, and none has a mark of a dispatch that went wrong. #633 part 1 went back twice for its text, once over a sentence that was wrong in the manager's own brief.
- **Every builder start needs 7,168 MB of available memory** (benjamininja/skills-plugins-hooks-agents#435); this project's `dispatch.json` sets no `memoryFloors`.
- **Long text stays out of shell commands.** The git guard reads a heredoc too and can take it for a push to `main`. Write the text with the file editor, and send a push in its own call.
- A script that imports a notebook module runs from the worktree it tests: the bootstrap puts the current folder's `notebooks/` first.
- While a reviewer runs, the manager stays in its folder: moving into a worktree refuses the reviewers' shell (PR #889 issuecomment-7996059441).
- **A first document review reads about 305,000 tokens, a re-check of one finding about 61,000** (PR #948 and PR #956, 2026-12-25). Name the few files a re-check needs.
- **A `cd` in a shell call carries over,** and the app then bars the way back to the main checkout. Use `git -C`, `-Project` or an absolute path. Inside a worktree a git command for another folder is refused, and a worktree with a session in it cannot be closed out.

### Decided since the last merged state PR (PR #896, 2026-12-23)

- 2026-12-24: `GOAL-RUN.md` is trimmed now, in a PR of its own (Ben, by button; #633 issuecomment-8044778013).
- 2026-12-24: the reference notes stay in `docs/reference/`, with a narrower ignore rule (Ben, by button; #633 issuecomment-8038653667).
- 2026-12-24: the branch sweep runs at every closeout (Ben, by button; #237 issuecomment-8037268806).
- 2026-12-23: the lane rules, all five (Ben, by button in the planner's chat; #884 issuecomment-8005577923).
- Merged on Ben's word since then: PRs #888, #903, #910, #914, #922 and #933. Each PR's own comment holds the word.
