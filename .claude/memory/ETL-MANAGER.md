# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-30, 16:41 UTC, session `cc22472c-de06-4856-b5ce-e63ae912a09f`, at work, **not prepared.** No compact since the clear. dff-planner reset this chat at 16:28 UTC. **Ben's `session-dispatch` word:** typed in this chat on 2026-12-30; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). `main` is at `d5da67a` (PR #1192); its `tests` run 52793220581 was not finished at this save. Two background waits of this session: that run, and the Daily Run 52792445592.

### Next (in order)

1. **`main` at `d5da67a`:** read its `tests` run 52793220581. Red means a revert PR and an Action for Ben.
2. **PR #1196** (#1182, medium): F1 and F2 are closed, a new blocking F12 is upheld, and the PR is back with its builder (issuecomment-8227712351). dff-planner is asked there whether the set-aside copy of the list may stay. Next, at the new head: this manager reads the lines of F12 to F14 itself, with no second round; then the re-proof and Ben's word (`CONTRIBUTING.md`). The ticket stays open until Ben has used the icon: his step comes to the queue after the merge.
3. **The first scheduled Daily Run after 12:50 UTC on 2026-12-30:** run 52792445592, started at 16:31 UTC, still going at 16:37. If it fails at the login, write that on #1006 (the password of `etl_writer` is new) and wait for the next green run. Read from it, and post on each ticket:
   - **#1125:** its body lists what; then it closes. A held `baseline`: #1135.
   - **#522:** issuecomment-8191136280 lists what; then dff-planner is asked whether it closes.
   - **#394:** issuecomment-8221430503 lists what; then it closes.
   - **#558:** issuecomment-8224857802 lists what (the season hold, and `02k`); #965 issuecomment-8189217908 has one line more.
   - **#551:** the `[shadow]` counts of the roster capture (PR #1177 is merged as `0960bcb`). A status other than `T` and `FA` gets `waits:planner` before brief 4. #551 issuecomment-8226018768.
4. **#1006:** at the next `count-hand-load`, is the count of older trades 3 or less for the right file (issuecomment-8226263787)?
5. **#1135,** then **#1173** (both low), once #1125 is closed.
6. **`scripts/run_pipeline.py`, one builder at a time, Ben's word for each merge:** #1109 has the turn (In flight). Then #1147 part 1 (Ben's go is in the queue), #1111, #1041, #1130, #981, #719 with #720, #996.
   **The next dispatches, in dff-planner's order (#884 issuecomment-8227376701):** #1106 (medium, Ben's go: its issuecomment-8227222109) with the turn on `docs/data_model.yml` and on migrations; #1195 (low), once dff-planner has moved its card to Ready. PR #1192 is merged, so nothing else holds them but a free place.
7. **#953:** Ben's two starts (in the queue); then read the published table, as issuecomment-8127306095 says, and close it. **#954** follows.
8. **#1006:** after Ben's first `count-hand-load`, read its log once: no name, and "from the time of its last commit" with "2 file(s)" or more; post the counts and close it.
9. **#1128** (low): #1004 is merged, so read its card. **#551** briefs 4 and 5 after one saved day of brief 3. **#391** (no go yet) after the list in 6, then #392, #393 and #906.

The order is dff-planner's, on #884; a go, a date and a hold stand on each ticket.

### Waiting

- **On Ben,** in the queue, dff-planner's entries: the go of #1147; the two starts of #953; the upload of the two Fantrax files and the start of `count-hand-load` (#1006).
- **On dff-planner:** one point of PR #1196 (item 2); the card of #1195; the go of #790 and #391.
- **Behind other tickets:** #523 on #1125 and #522; #111 on #523.

### In flight

- `e1182-upload-icon` (#1182, medium): session `ebea4449-caf7-4b94-ba04-e3451dfd0ba4`. It mends F12 and F13.
- `e1109-red-post-cause` (#1109, low, no go needed): session `de5b6234-e8c8-4afa-83af-bceac2ef747e`, dispatched on 2026-12-30. It holds the turn on `scripts/run_pipeline.py`.
- `e1194-pool-exit` (#1194, low, no go needed): session `3f30001b-012e-4ea3-9669-219f99a9db36`, dispatched on 2026-12-30. It takes no turn.
- Open PRs of this lane: #1196, last read at `255456c`. Two builders at work at most; three are for now, since PR #1196 came back after #1194 had started. No new one starts before two have ended.
- Worktrees, 16:37 UTC: merged and still there 0; no commit of its own 0; unknown 0; open PR 1; locked 2; no readable HEAD 0; refused for another reason 4; outside the folder 0. Loose branches: merged 0; open PR 0; tip differs from its merged PR's head 0; PR closed without a merge 0; no PR 0; could not be checked 0.

### Peers

- dff-planner, this lane's planner: app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`.
- dff-docs-manager: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`. It writes the queue and pulls the main checkout.
- dff-app-manager: `local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`.

### Reads and checks due

- **Each merge of a migration:** the advisors right before and right after (#884 issuecomment-8045324747). At the first one with another migration PR open: does `stale-prs` post its failing `validate` there; on #826.
- **After the next Close Day:** the count of `03b`'s repair of the draft year, on #1079 (issuecomment-8158974170); then it closes.
- **After the first daily run that applied a dynasty decision** (none up to 2026-12-29): the count of corrected ranking rows, on #1040.
- **From 2027-01-10:** the start times, on #1060.
- **Each dispatch with no go,** up to 2027-01-18: one line on #746 (issuecomment-8224855603; 20 so far, #1194 the last).

### Decided since the last merged state PR

Each word of Ben's stands on its PR or ticket.

- Merged: #1101, #1104, #1110, #1117, #1121, #1122, #1124, #1129, #1132, #1146, #1152, #1153, #1159, #1161, #1100, #1168, #1175, #1177, #1192 on Ben's word; #1171, #1179, #1185 and #1191 on Green alone.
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
