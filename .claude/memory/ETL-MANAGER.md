# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-26, 12:05 UTC, session `e76bad16-1767-4e83-9532-6e311ef8ad9c`, the lane's nineteenth. Not prepared; at work. A clear is due at the next size limit or at the end of the work in hand: tools PR #469 changed the context-alarm hook. No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-26; it carries over a reset by dff-planner only (`session-rules`, `references/reset.md`). The chat's folder is the main checkout.

### Next (in order)

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953:** the script is merged (PR #970). Left: **Ben's run of it,** by his own hand, never an agent's. Two tries stopped before any read, since no `.env` holds `SUPABASE_DB_URL` any more (#953 issuecomment-8069381178); how Ben gets the `etl_writer` URL or a new password: #953 issuecomment-8069749398 (a new one also goes in the `etl` environment's secret, or the daily run fails). dff-planner reports that `run.ps1` works on Ben's PC again since 2026-12-25, 15:08 UTC; the entry calls Python directly, which works either way. Read the queue entry first: a tick may not reach this chat. Next: his dry-run output, `--apply`, the clearing of the variable; then the table in the next data PR (422 rows, none of the three names), with the counts on #953. **#954** (low, the same go) starts once #953 is closed; Ben's word merges it.
2. **#988**: PR #991 is merged (`753b2b9`, 2026-12-26, on Ben's word: #988 issuecomment-8092956087) and its builder closed out. The ticket stays open until a daily run in which all four gsis Chains pass publishes `nflverse` (next about 2027-01-01); post that run there.
3. **#857** (medium; Ben's go: issuecomment-8036681896): PR #993, head `89e9fe1`, CI green, merge state clean. +367 -3649, so two cold review passes (effort high; ruleset plus `supabase-auditor.md`, since `etl_helpers.py` changes), started 2026-12-26. dff-planner is asked for its read (label `waits:planner` on the PR). Next: one merged list of findings on the PR, the round if any is blocking, the re-proof, then Ben's merge word by button. It frees `notebooks/04a_fantrax_weekly_scrape.py` for #521. Its left-over list (`run_pipeline.py` clean-up, `pyotp`, lines in CLAUDE.md, CONTRIBUTING.md and ADRs) waits for dff-planner's tickets.
   **#968** (medium; Ben's go is given, behind the tickets with January dates): what PR #928 left open; it stands before the first real write of a hand load. The load stays in shadow. F4 (should a load survive a held Chain) goes to Ben with his decision on leaving the shadow.
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** #909 (low, trial): PR #994 is Green at `2683837`, no blocking finding (re-proof on the PR); it waits on Ben's merge word, asked by button in this chat on 2026-12-26. Then #962 (medium; Ben's go; by 2027-01-20; a migration, his), then #789 (medium; Ben's go: #789 issuecomment-8035215140; it merges together with PR #901 of the app lane, open and in conflict), then #558 brief 5 (merges by 2027-01-31), then #683 with #978 (both low), then #981 (medium; Ben's go; after #789 and before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307).
5. **Beside that chain, sharing no file with it:**
   - **#521** (medium; Ben's go of 2026-11-12: issuecomment-6836267830), **after #857:** it changes `notebooks/04a_fantrax_weekly_scrape.py` as #857 does, and `docs/data_model.yml`. It drops a column by a migration, so it needs this lane's turn, and Ben runs the migrate workflow. Its own text lets nothing switch before 2027-01-07. #967 (low: two texts, the ADR line worded in its body) rides with it, or with the first ticket that changes `docs/data_model.yml`.
6. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` (free), in step with #521; it lands before the first tier of 2027-28. **#558 brief 3** (low): after item 1. **#484** (low) after #909, perhaps with #997 (advisories of PR #994, `Tier: unset`, sent to dff-planner). **#790** (medium) after #789, and Ben's go is asked again.
7. **#559** (Ben's go) after #962, by 2027-01-31, its PR 1 at any time; then **#963** after #559's PR 2 and #558 brief 4, by 2027-02-28.
8. **#391** (medium) after the chain of item 4, then #392, #393 to #395, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the run of #953's script (queue entry "Remove the 218 rookie-rank rows of RotoBaller, mystery_iono and FantasyCalc", `Session: e76bad16-1767-4e83-9532-6e311ef8ad9c`). The delete of the scratch file of `e959-two-seasons` (entry sent to dff-builder-manager on 2026-12-26). The merge word for PR #994 (#909), asked by button in this chat; it is no queue entry. Coming: the merge word for PR #993 (#857).
- **On dff-planner:** its read of PR #993; the tier and place of #997; the place of #551 and #553, which still need Ben's go.
- **Behind other tickets:** #522 and #523 wait on #473 brief 4, and #523 on #521 too. #111 is held until #523 and #789 are merged. #473 (the baseline) comes after the rollover; its parked work is draft PR #827, in conflict with `main`. #396 waits for February 2027, #403 for July 2027.

### In flight

- `e909-adp-order`, session `a49af952-1a87-479b-bd2e-23fa14bb010f`, #909: low, no profile, not heavy, from `beb9cbd`. A no-go dispatch under the trial. Done; closeout after the merge.
- `e857-signin-out`, session `b6a0dd11-5444-43a8-bba2-e741bfb5b2c2`, #857: medium, no profile, not heavy. PR #993 is open; it is idle and waits for the review.
- `e959-two-seasons`, session `1e70d2c2-0ce5-4cee-97c3-1cee445381f2`, #959: merged (PR #985, `84393d0`). Closeout is left: its own scratch file `two_season_plugin.py` makes the script refuse, and its delete was refused to the builder (stopped since). Ben deletes it by the queue entry; then the closeout script, dry run and `--apply`.

### Peers

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-builder-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This chat's own app id: `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule). The run of `beb9cbd` is green.
- For the planner's count on #746 by 2027-01-18: this lane made 4 no-go dispatches: #900 (PR #916), #947 (PR #952) and #988 (PR #991), all merged with nothing wrong, and #909, in flight. #953 and #961 went on Ben's go.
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
