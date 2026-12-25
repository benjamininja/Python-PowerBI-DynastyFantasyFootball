# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-25, 15:40 UTC, session `1f6768d5-cc89-4816-ab11-8794bdbc3285`, the lane's eighteenth. Not prepared; at work. No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-25; it carries over a reset by dff-planner only (`session-rules`, `references/reset.md`). The chat's folder is the main checkout. The block's size and the read list's bytes are counted at the next prep.

### Next (in order)

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540), #953 and #954 of today, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953:** PR #970 is merged (`bfe1e88`) and its builder closed out. Left: **Ben's run of the script,** by his own hand (the script's text says never an agent). The main checkout is pulled. The script refused twice before any read: `run.ps1` is blocked on Ben's PC (#976), and no `.env` holds `SUPABASE_DB_URL` any more (#953 issuecomment-8069381178). How Ben finds the `etl_writer` URL or sets a new password: #953 issuecomment-8069749398; a new password also goes in the `etl` environment's secret, or the daily run fails. A tick or a note in the pane may not reach this chat: read the queue entry first. Next: his dry-run output, then `--apply`, then the clearing of the variable. After it, look for the table in the next data PR (422 rows, none of the three names) and post the counts on #953. **#954** (low, the same go) starts once #953 is closed; Ben's word merges it.
2. **#558 brief 2 is done:** PR #938 is merged (`c9acb2e`) and its builder closed out. The main checkout is two merges behind; dff-builder-manager pulls at its next start.
3. **#961, PR #974 at `3a49db1`** (medium): CI passed at that head. dff-planner answered the review's F1 with way (a) (PR #974 issuecomment-8070093974), and the answer went to the builder at 15:39 UTC, with F4. If the ledger holds no labels on draft stints, the builder parks. Next: its fix, a fresh re-check of F1, the re-proof and Ben's word (`docs/data_model.yml`, notes only). The ticket closes on the counts of the first daily run after the merge; #868 of the app lane waits for that run.
4. **#959** (medium, heavy; Ben's go), on `main` by 2027-01-31: run 1 is done (3 failures, tests only: #959 issuecomment-8069922570), and the fixes are pushed. Run 2 of 2 has its go (15:40 UTC); **the end notice to tools-builder-manager is owed when it ends.** Then its PR, the review and the re-proof; it changes `tests/` only, so it merges on Green. **When this builder is stopped, send dff-app-manager one line:** its heavy mark holds the dispatch of #975 in the app lane.
   **#968** (medium; Ben's go is given, behind the tickets with January dates): what PR #928 left open; it stands before the first real write of a hand load. The load stays in shadow. F4 (should a load survive a held Chain) goes to Ben with his decision on leaving the shadow.
5. **`scripts/run_pipeline.py`, one builder at a time; #961 holds it now (item 3):** then #909 (low; its text is ready in #909 issuecomment-8067844595, and it may go under the low-tier trial), then #962 (medium; Ben's go; by 2027-01-20; a migration, his), then #789 (medium; Ben's go: #789 issuecomment-8035215140; it merges together with PR #901 of the app lane, open and in conflict), then #558 brief 5 (merges by 2027-01-31), then #683 with #978 (both low), then #981 (medium; Ben's go; after #789 and before #391), then #719 with #720 (medium; Ben's go is needed).
6. **Beside that chain, sharing no file with it:**
   - **#857,** ready since PR #928 merged (medium; Ben's go: issuecomment-8036681896). Copy its text (issuecomment-8043417324) to a file. Its lines that say PR #928 is open are wrong now: correct them before it is used. Checked at `01e7a18`: every file it names is there, and `playwright` is still needed. It and #961 both change `tests/test_no_fantrax_login.py`, so it starts after PR #974 merges. Then the dry run, the dispatch line, the apply; Ben's go covers the start when a slot is free. It removes a workflow file, so the planner reads the PR and Ben's word merges it.
   - **#521** (medium; Ben's go of 2026-11-12: issuecomment-6836267830), **after #857:** it changes `notebooks/04a_fantrax_weekly_scrape.py` as #857 does, and `docs/data_model.yml`. It drops a column by a migration, so it needs this lane's turn, and Ben runs the migrate workflow. Its own text lets nothing switch before 2027-01-07. #967 (low: two texts, the ADR line worded in its body) rides with it, or with the first ticket after PR #938 that changes `docs/data_model.yml`.
7. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` once PR #974 is merged, in step with #521; it lands before the first tier of 2027-28. **#558 brief 3** (low): free since #879 closed; after items 1 and 3. **#484** (low) after #909. **#790** (medium) after #789, and Ben's go is asked again.
8. **#559** (Ben's go) after #962, by 2027-01-31, its PR 1 at any time; then **#963** after #559's PR 2 and #558 brief 4, by 2027-02-28.
9. **#391** (medium) after the chain of item 5, then #392, #393 to #395, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the run of #953's script (queue entry, which still named the earlier id `5515d9f9-c07a-493d-a33f-9c1308262bc7` at 15:38 UTC; dff-builder-manager is asked to set `1f6768d5-cc89-4816-ab11-8794bdbc3285`). Coming: the word for PR #974; the go for #719 with #720.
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
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule). At this save the last green one was `49ba070`, and `c9acb2e` still ran.
- For the planner's count on #746 by 2027-01-18: this lane made 2 no-go dispatches, #900 (PR #916) and #947 (PR #952), both merged, and nothing went wrong. #953 and #961 went on Ben's go.
- count of worktrees, 2026-12-25 15:20 UTC: merged and still there 0; no commit of its own 0; unknown 0; open PR 3; locked 3; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: 0 in every bucket.

### Decided since the last merged state PR

What still steers open work:

- 2026-12-25: Ben's merge words, by button in this chat, for PR #970 (issuecomment-8069260212) and PR #938 (issuecomment-8069260786). A merge without his word in the session's own transcript was refused by the permission check.
- 2026-12-25: Ben's answers in dff-planner's chat: "Lift the date (Recommended)" for PR #938 (issuecomment-8066720328), and "Remove all three (Recommended)" for the hand-kept rookie ranks (#590, now #953 and #954).
- 2026-12-24: Ben's ruling, by button: the hand load reads the time in a download's name as Central (PR #928 issuecomment-8038479575).
- 2026-12-24: Ben's answer on F2 of PR #938, by button in dff-planner's chat: while no 2027-28 eligibility list exists, the last 2026-27 list decides whether a `Minor` is still one. In the same comment dff-planner accepts that a season is held by its Roster State or preseason rows (PR #938 issuecomment-8043276371).
- 2026-12-24: dff-planner's answers on N1 and N3 of PR #938, each from a rule of Ben's that already stands (PR #938 issuecomment-8044794113).

## Reference

- The order of every lane: #884 issuecomment-8046088876. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the dispatch script holds the floor itself, 7,168 MB at every count (its default; `.claude/dispatch.json` sets none). One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured on #633 (issuecomment-8039778634, issuecomment-8040382382): about 90,000 tokens before any read, and the limit at the first dispatch or before it, in the seventh to the thirteenth session. In the fifteenth it came with three reviews started and no dispatch made. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- `check_pii.py` refuses a file outside its repository. Check a comment's text before it is posted, never in the same batch.
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves go from a small clone of `state/dff-etl-manager` in the session's scratchpad** (sparse: `.claude/memory` and `scripts`). After a clear the write guard counts the folder of that branch's worktree as another session's and refuses a write there. The clone has no commit hook, so run its `scripts/check_pii.py` on each file by hand. Comment files are written there too, in `builder-state/`. The old worktree is level with `b2a7994` and is not used.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it. Piped straight to `Select-Object` it prints one empty row.
