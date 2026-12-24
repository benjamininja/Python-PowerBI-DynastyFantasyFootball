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

**Saved:** 2026-12-24, about 21:07Z, session `6e2287e0-9d21-41dd-9530-fe0da4005f2f` (the app's id of this chat: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), prepared for its clear, past 250,000 tokens. It has not compacted since its clear. Ben typed `session-dispatch` in it on 2026-12-24, between 19:43Z and 19:48Z. **This save is a check:** what stands below was read against GitHub or the code at `7986a71`, on Ben's ask of that evening (#884 issuecomment-8045269933). dff-planner read it a second time, and its corrections are in. Current block: 61 lines, about 9,600 bytes. Read list: about 60,300 bytes with the resolutions of #164 and #166 (dff-planner's count). To write here, a session started in the main checkout first enters this worktree with `EnterWorktree` (a hook refuses it otherwise; Ben, by button, 2026-12-23) and leaves it with keep.

### Next (in order)

1. **PR #948, the trim of `GOAL-RUN.md`: a draft that waits for its document review** (Refs #633; head `d979ff8`, branch `docs/goal-run-trim`, required checks passed; #633 issuecomment-8045006440). Ben's decision, by button: "Trim it now" (#633 issuecomment-8044778013). The PR body's table says where each removed line stands now. **Next action, in this order:** make the text changes listed below; mark the PR ready; start one document review (`session-rules`, `references/code-review.md`); send dff-planner the findings to rule, the wording of F1 included; then Ben's merge word by button, at its head. After the merge its worktree `goal-run-trim` and its branch go on the same word.
   - **Text changes before the review,** all ruled by dff-planner: (a) "until tools #142 merges" becomes "until tools #401 merges" (#884 issuecomment-8045324747); (b) "One merge word" takes the clean-up words of `session-rules`: Ben's word for a planner's or a manager's own PR covers its worktree and branch, removed by the closeout script's checks, never a `state/` branch (#237 issuecomment-8045980590); (c) lines 4 and 17 stop sending work to `RESUME.md`, whose standing rules are cut on this branch (where each stands now: #633 issuecomment-8043960992); (d) the PR body's table misses one removed line, "Opus plans the work and does not build it" (line 341 on `main`): list it or restore it; (e) the table gets a row for each of a to c.
   - The merge question tells Ben two things: the file is still 4,057 bytes over its budget of 20,000, and a further cut would take rule text that is in force; and the saving is about 2,000 tokens a start, not the 3,000 the first button said.
   - It carries F1 of PR #914 (issuecomment-8035129486), the clause for `scripts/reproof.py` in the closed list.
2. **#633 part 3, the end of `RESUME.md`.** The file on this branch now holds only the eight facts that wait for a home; the inventory is #633 issuecomment-8043960992. **Next action,** once the planner's PR has taken `RESUME.md` and the #164 and #166 resolutions off the start read list (#884 issuecomment-7998652745): the plan to Ben by button, then one PR that moves the facts, removes the file and corrects each line that names it (search again: PR #948 moves the lines of `GOAL-RUN.md`). Ben's word merges it.
   - The planner's PRs come in this order: the six notes that are left (part 2), then the two role files, which takes Ben's yes to its plan first. Neither is open.
   - Part 2 of #633 is the planner's own PR, with F12, F15, F16 and F17 of the review (#633 issuecomment-8040336136). #895 follows it (backlog, so it needs Ben's word).
3. **Nothing else** in `lane:general` or `lane:docs` is ready: #895 and #620 are backlog, #814 is held, the rest are owner-led or have no build tier. #237, the standing cleanup ticket, has no open box (issuecomment-8043005083). #935, #942, #944, #945 and #946 are `lane:app`, each with its tier.
4. **Lanes** (#884): dff-etl-manager and dff-app-manager are running. This manager takes `lane:general` and `lane:docs` only. The order of all work: #884 issuecomment-8046088876.
5. **`CLAUDE.md` line 133 and `CONTRIBUTING.md` lines 109 and 172 still name `--delete-branch`,** against the merge line under Reads: the planner's PR.
6. **The next state PR,** at a check-in with Ben, carries this file and the short `RESUME.md`. **It waits until PR #948 has merged:** before that, lines 4 and 17 of `GOAL-RUN.md` on `main` send work to the standing rules of `RESUME.md`, which are cut here. GitHub deletes this branch at its merge: take `main` in and push it again right after.

### Waiting

- **On Ben:** the clear. The owner's queue holds no entry.
- **On the planner:** its two PRs of #633 (item 2); a ruling on facts 4, 6 and 8 of `RESUME.md`; the `--delete-branch` lines (item 5). The findings on PR #948 come to it once the review has run.
- **On a builder:** nothing.

### In flight

- Builders: none of this manager's.
- Open PRs: #948 (item 1). None of the others is this manager's: #901 and #943 (app lane); #928 and #938 (etl lane); #865 (draft, planner, #673); #827 (draft, #473, parked, etl lane); #563 (#556, backlog, app lane).
- Background tasks: none.

### The ground

- `main` is at `7986a71` (PR #937), its `tests` run is green, and the main checkout is level with it (20:15Z). `etl-daily` is green on each day from 2026-12-21 to 2026-12-24. The go-word trial is in force to 2027-01-18 (low and haiku, not held).
- The workflows and the main checkout's `.venv` are on Python 3.15 and install from the lock. In a light environment a notebook runs with `-m nbconvert`; `-m jupyter nbconvert` fails there.
- The Discord bot is in planned downtime; its host is chosen in February 2027 (#875, owner-led).

### Peers

dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`), dff-etl-manager (`local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager (`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, queue id `ba9ff40c-b011-4a0a-a3c0-e97d11d50e7b`), tools-owner-queue-manager (`local_cebbdac0-e37f-4974-91ef-046c7178ad30`), tools-planner (`local_067af4c2-4976-499b-9490-ff0135bdfd03`), dugout-standard-planner (`local_c7832ab2-0100-4f84-8ce1-b1984368d05a`), and by name dugout-standard-builder-manager, dugout-standard-app-manager and dugout-standard-docs-manager. A clear changes a queue id, never a `local_` id.

### Reads and checks due

- **Every hand-over of this manager gives Ben four lines to type,** each in its own code block, beside the one line to dff-planner: `/clear`, the full path of this file on the PC, the start line with the stop text, the `session-dispatch` command (Ben, by button, 2026-12-24; benjamininja/skills-plugins-hooks-agents#417 issuecomment-8039383263).
- **Merge without `--delete-branch`** (benjamininja/skills-plugins-hooks-agents#445): with it, `gh` also removes the worktree that holds the PR's branch, past `closeout.py`'s checks. GitHub deletes the head branch at a merge by itself.
- **The branch sweep** (`closeout.py --branches`, a dry run, then `--apply`) runs at every closeout with no further word, merged branches on GitHub included (Ben, #237 issuecomment-8037268806). Look at what a branch of another lane holds before the apply run. Last run: #237 issuecomment-8044309742.
- **The first merge of a migration with another migration PR open:** look whether `stale-prs` could post its status (PR #904 issuecomment-8033669974). No migration has merged since 2026-12-23.
- tools-builder-manager's notices before a pull that changes shared rules come to this manager alone; one that changes something under running builders goes to all three managers (#884 issuecomment-8034008525).
- **The no-go dispatches of the second trial,** for the planner's count on #746 by 2027-01-18: #859, #604 (PR #881), #878 (PR #883), #637 (PR #891), #408 (PR #892), #589 (PR #893), #568 (PR #894) and #633 part 1 (PR #933). All are merged, and none has a mark of a dispatch that went wrong. #633 part 1 went back twice for its text, once over a sentence that was wrong in the manager's own brief.
- **Every builder start needs 7,168 MB of available memory** (benjamininja/skills-plugins-hooks-agents#435); this project's `dispatch.json` sets no `memoryFloors`.
- **Long text stays out of shell commands.** The git guard reads a heredoc too and can take it for a push to `main`. Write the text with the file editor, and send a push in its own call.
- A script that imports a notebook module runs from the worktree it tests: the bootstrap puts the current folder's `notebooks/` first.
- While a reviewer runs, the manager stays in its folder: moving into a worktree refuses the reviewers' shell (PR #889 issuecomment-7996059441).
- **A `cd` in a shell call carries over,** and the app then bars the way back to the main checkout. Use `git -C`, `-Project` or an absolute path. Inside a worktree a git command for another folder is refused, and a worktree with a session in it cannot be closed out.

### Decided since the last merged state PR (PR #896, 2026-12-23)

- 2026-12-24: `GOAL-RUN.md` is trimmed now, in a PR of its own (Ben, by button; #633 issuecomment-8044778013).
- 2026-12-24: the reference notes stay in `docs/reference/`, with a narrower ignore rule (Ben, by button; #633 issuecomment-8038653667).
- 2026-12-24: the branch sweep runs at every closeout (Ben, by button; #237 issuecomment-8037268806).
- 2026-12-23: the lane rules, all five (Ben, by button in the planner's chat; #884 issuecomment-8005577923).
- Merged on Ben's word since then: PRs #888, #903, #910, #914, #922 and #933. Each PR's own comment holds the word.
