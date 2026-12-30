# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-30, 18:03 UTC, session `73e77a2e-cb30-41e7-b4cb-d7a1c8b8eeb0`. **Prepared, at the size alarm of 300K.** No compact since the clear. One builder is listed (In flight); no background run and no subagent of this session is left. **Ben's `session-dispatch` word:** typed in this chat on 2026-12-30; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). `main` is at `9bb125a` (PR #1202); its `tests` run 52807371402 was not finished at this save. This block: 53 lines, about 5,500 bytes.

### Next (in order)

1. **Read `main`'s `tests` run 52807371402** on `9bb125a`; no merge before it is green.
2. **#1106:** its builder reports PR #1203 green at `78cedd4`; nothing of it is checked yet. Next: two review passes, dff-planner's read, the re-proof and Ben's word (In flight).
   **First dispatch: #1204** (low, Ben's go is his "Two files" answer, #1006 issuecomment-8229923581), once its card is in Ready: Ben's first upload waits for it. Both his trade files stand on the PC and fit its design (its newest comment). Then #1195 (low, no go needed).
   **#1182** closes after Ben's first upload, which waits for #1204. After that merge, one line to dff-planner, which writes his queue entry.
3. **#1006:** at the next `count-hand-load`, is the count of older trades 3 or less for the right file (issuecomment-8226263787)?
4. **The next dispatches, in dff-planner's order (#884 issuecomment-8228570364), two builders at work at most.** With a turn on tables and migrations, one after the other: #1106 (In flight), #551 brief 4 (medium, whole in its issuecomment-8228548282), #1147 PR 1 (Ben's go: its issuecomment-8227578716; it takes the turn on `scripts/run_pipeline.py` too), #1111. With no turn: #1195, #1128, #1173 (free to start: #522 brief 2 is merged), #1135 (on `main` by 2027-02-15).
5. **`scripts/run_pipeline.py`, one builder at a time, Ben's word for each merge:** the turn is free (#1109 is merged). Next #1147 PR 1, #1111, #1041, #1130, #981, #719 with #720, #996. Ben's word ahead for #981, #719 with #720 and #1041 counts since 2026-12-30 (#884 issuecomment-8229899272): read "A word in advance" in `references/merge.md` of `session-rules` first.
6. **#953:** Ben's two starts (in the queue); then read the published table, as issuecomment-8127306095 says, and close it. **#954** follows.
7. **#1006:** after Ben's first `count-hand-load`, read its log once: no name, and "from the time of its last commit" with "2 file(s)" or more; post the counts and close it.
8. **#551** brief 5 after brief 4. **#391** (no go yet) after the list in 5, then #392, #393 and #906.

The order is dff-planner's, on #884; a go, a date and a hold stand on each ticket.

### Waiting

- **On Ben,** in the queue: dff-planner's entries: the two starts of #953; the upload of the two Fantrax files and the start of `count-hand-load` (#1006).
- **On dff-planner:** the go of #790 and #391.
- **Behind other tickets:** #523 on #522; #111 on #523.

### In flight

- `e1106-refused-reason` (#1106, medium, Ben's go: its issuecomment-8227222109): session `0b5940f8-7ca9-429d-8c49-22f6c268b6bd`, a fresh one since the first ended at its save (its issuecomment-8229349930), from `719c010`. Over 600 lines: two passes at the review, and dff-planner's read for `tests/test_generate_migrations_owner.py`, which its ticket does not name. It holds the turn on `docs/data_model.yml` and on migrations. The supabase-auditor's file is a further ruleset at its review.
- Open PRs of this lane: #1203 (#1106) at `78cedd4`, waiting for this manager. Two builders at work at most. A new builder is named `dff-e<ticket>-<subject>` (#1200); the one above keeps its name.
- Worktrees, 17:56 UTC: merged and still there 0; no commit of its own 0; unknown 0; open PR 1; locked 2; no readable HEAD 0; refused for another reason 4; outside the folder 0. Loose branches: 0 in every class.

### Peers

- dff-planner, this lane's planner: app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`.
- dff-docs-manager: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`. It writes the queue and pulls the main checkout.
- dff-app-manager: `local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`.

### Reads and checks due

- **Each merge of a migration:** the advisors right before and right after (#884 issuecomment-8045324747). At the first one with another migration PR open: does `stale-prs` post its failing `validate` there; on #826.
- **The next Daily Run (2026-12-31):** `02i` writes neither scored table when no new game was played (#1125 issuecomment-8228143831); written there only if it does. And the `[shadow] roster_capture` line: a status code, for #551. And the lines of `04q_period_points` with the shared slots, posted on #522 as its issuecomment-8229747520 asks: under 14 teams within 0.01 in period 11 or 12 goes to dff-planner.
- **After the next Close Day:** the count of `03b`'s repair of the draft year, on #1079 (issuecomment-8158974170); then it closes.
- **After the first daily run that applied a dynasty decision** (none up to 2026-12-29): the count of corrected ranking rows, on #1040.
- **From 2027-01-10:** the start times, on #1060.
- **Each dispatch with no go,** up to 2027-01-18: one line on #746 (issuecomment-8224855603; 20 so far, #1194 the last).

### Decided since the last merged state PR

Each word of Ben's stands on its PR or ticket.

- Merged: #1101, #1104, #1110, #1117, #1121, #1122, #1124, #1129, #1132, #1146, #1152, #1153, #1159, #1161, #1100, #1168, #1175, #1177, #1192, #1196, #1197 on Ben's word; #1171, #1179, #1185, #1191, #1199 and #1202 on Green alone.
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
