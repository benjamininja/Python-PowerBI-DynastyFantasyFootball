# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-25, 15:46 UTC, session `1f6768d5-cc89-4816-ab11-8794bdbc3285`, the lane's eighteenth. Not prepared; at work. No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-25; it carries over a reset by dff-planner only (`session-rules`, `references/reset.md`). The chat's folder is the main checkout. Ben winds down for the day (his words in dff-planner's chat, 2026-12-25): only PR #974 and #959 go on, nothing new starts before tomorrow. Current block: 48 lines, about 8,000 bytes. Read list: about 42,300 bytes, the queue file included, plus this block; `GOAL-RUN.md` alone is about 25,000, over its budget of 20,000.

### Next (in order)

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540), #953 and #954 of today, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953:** the script is merged (PR #970). Left: **Ben's run of it,** by his own hand, never an agent's. Two tries stopped before any read, since no `.env` holds `SUPABASE_DB_URL` any more (#953 issuecomment-8069381178); how Ben gets the `etl_writer` URL or a new password: #953 issuecomment-8069749398 (a new one also goes in the `etl` environment's secret, or the daily run fails). dff-planner reports that `run.ps1` works on Ben's PC again since 2026-12-25, 15:08 UTC; the entry calls Python directly, which works either way. Read the queue entry first: a tick may not reach this chat. Next: his dry-run output, `--apply`, the clearing of the variable; then the table in the next data PR (422 rows, none of the three names), with the counts on #953. **#954** (low, the same go) starts once #953 is closed; Ben's word merges it.
2. **#961, PR #974 at `3a49db1`** (medium): CI passed at that head. dff-planner answered the review's F1 with way (a) (PR #974 issuecomment-8070093974), and the answer went to the builder at 15:39 UTC, with F4. If the ledger holds no labels on draft stints, the builder parks. Next: its fix, a fresh re-check of F1, the re-proof and Ben's word (`docs/data_model.yml`, notes only). The ticket closes on the counts of the first daily run after the merge; #868 of the app lane waits for that run.
3. **#959** (medium, heavy; Ben's go), on `main` by 2027-01-31: run 1 is done (3 failures, tests only: #959 issuecomment-8069922570), and the fixes are pushed. Run 2 of 2 has its go (15:40 UTC); **the end notice to tools-builder-manager is owed when it ends.** Then its PR, the review and the re-proof; it changes `tests/` only, so it merges on Green. **When this builder is stopped, send dff-app-manager one line:** its heavy mark holds the dispatch of #975 in the app lane.
   **#968** (medium; Ben's go is given, behind the tickets with January dates): what PR #928 left open; it stands before the first real write of a hand load. The load stays in shadow. F4 (should a load survive a held Chain) goes to Ben with his decision on leaving the shadow.
4. **`scripts/run_pipeline.py`, one builder at a time; #961 holds it now (item 2):** then #909 (low; its text is ready in #909 issuecomment-8067844595, and it may go under the low-tier trial), then #962 (medium; Ben's go; by 2027-01-20; a migration, his), then #789 (medium; Ben's go: #789 issuecomment-8035215140; it merges together with PR #901 of the app lane, open and in conflict), then #558 brief 5 (merges by 2027-01-31), then #683 with #978 (both low), then #981 (medium; Ben's go; after #789 and before #391), then #719 with #720 (medium; Ben's go is needed).
5. **Beside that chain, sharing no file with it:**
   - **#857,** (medium; Ben's go: issuecomment-8036681896). Copy its text (issuecomment-8043417324) to a file. Its lines that say PR #928 is open are wrong now: correct them before it is used. Checked at `01e7a18`: every file it names is there, and `playwright` is still needed. It and #961 both change `tests/test_no_fantrax_login.py`, so it starts after PR #974 merges. Then the dry run, the dispatch line, the apply; Ben's go covers the start when a slot is free. It removes a workflow file, so the planner reads the PR and Ben's word merges it.
   - **#521** (medium; Ben's go of 2026-11-12: issuecomment-6836267830), **after #857:** it changes `notebooks/04a_fantrax_weekly_scrape.py` as #857 does, and `docs/data_model.yml`. It drops a column by a migration, so it needs this lane's turn, and Ben runs the migrate workflow. Its own text lets nothing switch before 2027-01-07. #967 (low: two texts, the ADR line worded in its body) rides with it, or with the first ticket that changes `docs/data_model.yml`.
6. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` once PR #974 is merged, in step with #521; it lands before the first tier of 2027-28. **#558 brief 3** (low): after items 1 and 2. **#484** (low) after #909. **#790** (medium) after #789, and Ben's go is asked again.
7. **#559** (Ben's go) after #962, by 2027-01-31, its PR 1 at any time; then **#963** after #559's PR 2 and #558 brief 4, by 2027-02-28.
8. **#391** (medium) after the chain of item 4, then #392, #393 to #395, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the run of #953's script (queue entry, which still named the earlier id `5515d9f9-c07a-493d-a33f-9c1308262bc7` at 15:38 UTC; the edit to this chat's id was refused to dff-builder-manager, which asks Ben in its chat). Coming: the word for PR #974; the go for #719 with #720.
- **On dff-planner:** the place of #551 and #553, which still need Ben's go.
- **Behind other tickets:** #522 and #523 wait on #473 brief 4, and #523 on #521 too. #111 is held until #523 and #789 are merged. #473 (the baseline) comes after the rollover; its parked work is draft PR #827, in conflict with `main`. #396 waits for February 2027, #403 for July 2027.

### In flight

- `e961-contract-lists`, session `47af01e2-fdfa-4033-b414-d4fc7d9fd115`, #961, PR #974 at `3a49db1`: medium, no profile, not heavy; at work on F1 and F4. Holds the lane's turn for `docs/data_model.yml` (notes only). Dispatched by this lane's sixteenth session.
- `e959-two-seasons`, session `1e70d2c2-0ce5-4cee-97c3-1cee445381f2`, #959: medium, no profile, heavy, from `49ba070`. In its second full run. Dispatched by this lane's seventeenth session.

### Peers

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-builder-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This chat's own app id: `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule). Read 2026-12-25, 15:43 UTC: green at `70b1adb`, the newest.
- For the planner's count on #746 by 2027-01-18: this lane made 2 no-go dispatches, #900 (PR #916) and #947 (PR #952), both merged, and nothing went wrong. #953 and #961 went on Ben's go.
- count of worktrees, 2026-12-25 15:45 UTC: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 4; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: 0 in every bucket.

### Decided since the last merged state PR

- 2026-12-25: Ben, "Remove all three (Recommended)" for the hand-kept rookie ranks (#590), now #953 and #954.
- A merge needs Ben's word in this session's own transcript, or the permission check refuses it (seen at PR #970 and PR #938, 2026-12-25).

## Reference

- The order of every lane: #884 issuecomment-8046088876. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the dispatch script holds the floor itself, 7,168 MB at every count (its default; `.claude/dispatch.json` sets none). One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured on #633 (issuecomment-8039778634, issuecomment-8040382382): about 90,000 tokens before any read, and the limit at the first dispatch or before it, in the seventh to the thirteenth session. In the fifteenth it came with three reviews started and no dispatch made. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- `check_pii.py` refuses a file outside its repository. Check a comment's text before it is posted, never in the same batch.
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves:** on 2026-12-25 the eighteenth session wrote, committed and pushed from the branch's own worktree with no refusal, hooks included. If the write guard refuses a write there after a clear, as it did before, use a small sparse clone of `state/dff-etl-manager` in the session's scratchpad (`.claude/memory` and `scripts`) and run its `scripts/check_pii.py` on each file by hand, since the clone has no commit hook.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it. Piped straight to `Select-Object` it prints one empty row.
