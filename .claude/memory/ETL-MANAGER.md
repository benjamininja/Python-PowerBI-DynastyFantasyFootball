# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-30, 16:20 UTC, session `a742f434-2220-4fd0-9b31-9408d6e87916`. At work, not prepared; reset by dff-planner at 15:42 UTC. No compact since the clear. Two builders at work (In flight). Two subagents run: the review of PR #1196. One background run: `main`'s `tests` at `3c00cc1`. **Ben's `session-dispatch` word:** typed in this chat on 2026-12-30; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). `main`'s `tests` at `700cdce` (PR #1185) finished green; another lane's merge `a8719b1` came after it and is not read yet.

### Next (in order)

1. **PR #1191** (#1004, medium) at `1d03b81`: Green, re-proof posted (issuecomment-8226743866). It merges on Green alone once `main`'s `tests` are green at its newest commit.
2. **PR #1192** (#484 with #997, low) at `a20cc55`: reviewed twice, no blocking finding (issuecomment-8226906590); its builder mends F1 to F3 in one commit, F4 is #1195. dff-planner's read is asked (issuecomment-8226840489, `waits:planner`). Next, at the new head: read that commit, the re-proof and Ben's word (`docs/`, `data/README.md`). It and #1191 both change `notebooks/README.md`: read its merge state again after #1191.
   **PR #1196** (#1182, medium) at `f272a54`: two review passes run (679 lines, high). No review comment there: start both again. Then the re-proof and Ben's word (`CONTRIBUTING.md`). The ticket stays open until Ben has used the icon. After its merge, Ben's step with the icon goes to the queue.
3. **The first scheduled Daily Run after 12:50 UTC on 2026-12-30:** not started at 15:49 UTC. If it fails at the login, write that on #1006 (the password of `etl_writer` is new) and wait for the next green run. Read from it, and post on each ticket:
   - **#1125:** its body lists what; then it closes. A held `baseline`: #1135.
   - **#522:** issuecomment-8191136280 lists what; then dff-planner is asked whether it closes.
   - **#394:** issuecomment-8221430503 lists what; then it closes.
   - **#558:** issuecomment-8224857802 lists what (the season hold, and `02k`); #965 issuecomment-8189217908 has one line more.
   - **#551:** the `[shadow]` counts of the roster capture (PR #1177 is merged as `0960bcb`). A status other than `T` and `FA` gets `waits:planner` before brief 4. #551 issuecomment-8226018768.
4. **#1006:** at the next `count-hand-load`, is the count of older trades 3 or less for the right file (issuecomment-8226263787)?
5. **#1135,** then **#1173** (both low), once #1125 is closed.
6. **`scripts/run_pipeline.py`, one builder at a time, Ben's word for each merge; the turn is free, and so are the ones on `docs/data_model.yml` and migrations:** #1109, #1147 PR 1 (no brief and no go yet), #1111, #1041, #1130, #981, #719 with #720, #996.
7. **#953:** Ben's two starts (in the queue); then read the published table, as issuecomment-8127306095 says, and close it. **#954** follows.
8. **#1006:** after Ben's first `count-hand-load`, read its log once: no name, and "from the time of its last commit" with "2 file(s)" or more; post the counts and close it.
9. **#1128** (low) after #1004. **#551** briefs 4 and 5 after one saved day of brief 3. **#391** (no go yet) after the list in 6, then #392, #393 and #906.

The order is dff-planner's, on #884; a go, a date and a hold stand on each ticket.

### Waiting

- **On Ben,** both dff-planner's queue entries: the two starts of #953; the upload of the two Fantrax files and the start of `count-hand-load` (#1006).
- **On dff-planner:** the `held` label of #997, whose hold has ended; #1194 and #1195 (tier, and what is built); the read of PR #1192; the brief and the go of #1147 PR 1; the go of #790 and #391.
- **Behind other tickets:** #523 on #1125 and #522; #111 on #523.

### In flight

- `e1004-claimed-contract` (#1004, medium): session `85b11475-fd11-45f4-8b87-8faa3edb9392`. Its PR is open, and it is idle.
- `e1182-upload-icon` (#1182, medium): session `ebea4449-caf7-4b94-ba04-e3451dfd0ba4`, its PR is open, and it is idle.
- `e484-one-draftsharks-step` (#484 with #997, low): session `b142d5b7-77a7-4222-8cc2-ed3542cb6a4f`, Its PR is open, and it is at work on the three mends.
- Open PRs of this lane: #1191 at `1d03b81`, #1192 at `a20cc55`, #1196 at `f272a54`. Two builders at work at most.
- Worktrees, 15:49 UTC: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 5; no readable HEAD 0; refused for another reason 4; outside the folder 0. Loose branches: 0 in every class.

### Peers

- dff-planner, this lane's planner: app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`.
- dff-docs-manager: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`. It writes the queue and pulls the main checkout.
- dff-app-manager: `local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`.

### Reads and checks due

- **Each merge of a migration:** the advisors right before and right after (#884 issuecomment-8045324747). At the first one with another migration PR open: does `stale-prs` post its failing `validate` there; on #826.
- **After the next Close Day:** the count of `03b`'s repair of the draft year, on #1079 (issuecomment-8158974170); then it closes.
- **After the first daily run that applied a dynasty decision** (none up to 2026-12-29): the count of corrected ranking rows, on #1040.
- **From 2027-01-10:** the start times, on #1060.
- **Each dispatch with no go,** up to 2027-01-18: one line on #746 (issuecomment-8224855603; 18 so far, #484 the last).

### Decided since the last merged state PR

Each word of Ben's stands on its PR or ticket.

- Merged: #1101, #1104, #1110, #1117, #1121, #1122, #1124, #1129, #1132, #1146, #1152, #1153, #1159, #1161, #1100, #1168, #1175, #1177 on Ben's word; #1171, #1179 and #1185 on Green alone.
- Other decisions: #1045, #558, #551, #1040, #953; career games count (#544 issuecomment-8224858543); dff-planner's rulings on #1056 and PR #1171.

## Reference

- `tests/test_public_texts.py` runs in the `checks` job and goes red on a PR that makes a fact in `README.md` or `CONTRIBUTING.md` untrue (PR #1048).
- A merge that adds a migration is not made while a Daily Run is going: `etl-daily.yml` and `migrate.yml` do not wait for each other (PR #1062 issuecomment-8126158106).
- GitHub starts the daily run 2 to 22 hours late (#1060), so no check that waits for one counts on an hour.
- A planned drop of more than 20% of a table's rows is held by the shrink Gate, and the hold puts the rows back in the database (#953).
- What waits for the ledger to leave the shadow: #1072 issuecomment-8224857052.
- Before each merge: which tickets it closes, `gh pr view <n> --json closingIssuesReferences`. PR #1008's text closed #953 by accident.
- Memory: the dispatch script holds the floor itself, 7,168 MB. One builder holds about 450 MB.
- Start-up: about 90,000 tokens before any read (#633 issuecomment-8040382382). A reference file is read only when a step needs it. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- `dispatch.ps1 -Apply` is run without `2>&1`, which stops it at git's first line.
- A builder's idle session holds its worktree's lock: `claude stop <short id>`, the closeout with `--apply`, then `claude rm <short id>`.
- Drafts are written with their full scratchpad path, never after a `cd`. Never `cd` into a builder's worktree: it moves this session there.
- A command or a comment whose text names a push is refused by the git guard. Such a comment is written with the Write tool and posted in a call of its own; for a read, use Grep and Read.
- `check_pii.py` of the main checkout reads a scratchpad file too (since #984); a missing file inside the repository counts as clean.
- State saves go through the branch's own worktree, hooks included. If the write guard refuses that: a small sparse clone of `state/dff-etl-manager`, with its `scripts/check_pii.py` run by hand, since the clone has no commit hook.
- `.claude/dispatch.json` has no `builderToken`, so a builder pushes a workflow file itself (PR #1159, PR #1161, PR #1175). Its form is `git push -u origin <branch>`; `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it.
