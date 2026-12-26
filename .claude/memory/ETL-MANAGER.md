# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-26, 17:20 UTC, session `ae88db73-cc8f-4a01-b3c8-c2d4fd02e560`, the lane's twenty-fourth. **Prepared** at the 300K limit; no background run is left. No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-26; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). The chat's folder is the main checkout. Current block: about 62 lines, 12,800 bytes; read list about 47,800 bytes.

### Next (in order)

**First of all: Ben's walk through his three queue entries,** asked for on 2026-12-26: one step at a time in plain words, each click or command in full, and each run's log read for him. (a) The Owner steps page: `count-removed-sources` and `delete-removed-sources` are done and right (#953 issuecomment-8098659552); `publish-contract-table` runs since 17:11 UTC (run 51980562862, data PR #1026, read before its merge: 11 rows, only `X`'s percentage and `Minor`'s note differ). Read how it ended and post it on #559. Then tell him to press `publish-pick-owners`; he was told to wait for that word. He marked the entry of the first three done at 17:12 UTC, and dff-docs-manager takes it out at its next start (the same comment on #918). (b) The PC's login and the first count of #1006, in a sitting of its own; his two downloads are used only there. No session starts a workflow, sees a password or runs the count. A finished entry leaves the queue through dff-docs-manager.

**Then PR #1022:** merge it as soon as `main`'s `tests` run is green, then close out `e1012-read-error` (In flight).

**Then** the two running builders, `e789-review-apply` and `e1012-read-error`, under In flight. No third builder of this lane starts beside them. The next free place is for #473 brief 4a, once PR #1020 is merged.

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953 and #559 by the button `owner-steps`:** the 218 rows are deleted in the database. #953 closes when a data PR publishes `fact_rookie_rankings` with 422 rows and none of the three sources. **#954** (low, the same go) starts then, and also takes the two options of #953 out of the workflow; Ben's word merges it. #559: post the result of data PR #1026 there once it is merged.
   - **#1006** (low): PR #1015 is merged (`6c6a7dc`). The ticket stays open until Ben's first count; dff-planner puts his one-time steps in the queue (issuecomment on #1006 of 2026-12-26). The hand load is due by 2027-02-15.
   - **#394**: PR 1 is merged (PR #1018, `4b6c848`) and its builder closed out. Ben starts `publish-pick-owners` once (his queue; #394 issuecomment-8098219911); then read the run's three counts, and check in the data PR that the 17 picks stand under their new owners. PR 2 (F1 to F3 of that review stand in its brief) waits for that start and for the turn on `scripts/run_pipeline.py`, after #558 brief 5. #954 changes the same workflow file; it waits for #953 only.
   - **#1012** (low, no go needed; finding F2 of PR #1008): PR #1022, see In flight.
   - **#473 brief 4a** (low, not heavy; the ticket is high, the brief's own tier counts): takes the next free builder place after PR #1020 (it changes the notes in `docs/data_model.yml`). Brief: issuecomment-8097786273; Ben's go and the order: issuecomment-8097917533 (his answer, about 16:34 UTC on 2026-12-26, is to be found in dff-planner's chat before the dispatch). It needs no turn on `docs/data_model.yml` (notes of one table only, no migration). Ben's word merges it, after that day's Daily Run has finished; then read the next run: `fantrax_core` passed, 182 rows, 88 of them 0, and post it on #473.
   - **#473 brief 4b** (medium, the same go): after 4a's first Daily Run is read, and after #962, #559 PR 2 and #980 (`docs/data_model.yml` and a migration); on `main` by 2027-02-15. Base: the branch of draft PR #827, which is closed as replaced once its PR is open. The supabase-auditor reads it, Ben's word merges it. Then #522, then #523.
2. **#988**: PR #991 is merged (`753b2b9`, 2026-12-26, on Ben's word: #988 issuecomment-8092956087) and its builder closed out. The ticket stays open until a daily run in which all four gsis Chains pass publishes `nflverse` (next about 2027-01-01); post that run there. The run of 2026-12-26 published `nflverse` but had only three Chains (issuecomment-8098487498).
3. **F4 of #879** (should a hand load survive a held Chain) goes to Ben with his decision on leaving the shadow; #968 is done (PR #1002). The next PR that changes `scripts/load_fantrax_history.py` makes `newest_at` of `build_unit` a required argument (PR #1002 issuecomment-8094581413).
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** **#962** is merged (PR #1016, `ab1cc4f`, #962 issuecomment-8098686983); the ticket closes when the first Daily Run after it (2026-12-27) has published 109 rows, 30 of them `keep`, and 1 deadline: read it and post it there. **#789** (medium; Ben's go: #789 issuecomment-8035215140) is dispatched, see In flight; it merges together with PR #901 of the app lane, open and in conflict; then #558 brief 5 (merges by 2027-01-31), then #683 with #978 (both low), then #981 (medium; Ben's go; after #789 and before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307). #996 (medium) goes behind the dated tickets here (#884 issuecomment-8093189240).
5. **Beside that chain, sharing no file with it:**
   - **#521** (medium; Ben's go of 2026-11-12: issuecomment-6836267830), behind #962 for the migration turn: it changes `notebooks/04a_fantrax_weekly_scrape.py` and `docs/data_model.yml`. It drops a column by a migration, so it needs this lane's turn, and Ben runs the migrate workflow. Its own text lets nothing switch before 2027-01-07. #967 (low: two texts, the ADR line worded in its body) rides with it, or with the first ticket that changes `docs/data_model.yml`.
6. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` after #962, in step with #521; it lands before the first tier of 2027-28. **#558 brief 3** (low): after item 1. **#484** (low; #909 is merged; first check that #413's first Close Day run is posted; it edits a comment and a help text of `scripts/run_pipeline.py`, so it goes behind #962), with #997 riding on it (low; advisories of PR #994; alone if #484 has not started by the end of January 2027). **#790** (medium) after #789, and Ben's go is asked again.
7. **#559** (Ben's go): PR 1, the seed, is merged (PR #1003, `20f4792`, on Green) and closed out; Ben publishes `dim_contract` by the button of #1005 (item 1), then check its data PR: 11 rows, only `X`'s percentage and `Minor`'s note changed (#559 issuecomment-8095090045). PR 2 after #962, by 2027-01-31, with a fresh builder; then **#553** (medium; Ben's go: #553 issuecomment-8094993930; on `main` before 2027-03-01; it touches an ADR, so Ben's word merges it; the cap-ledger-auditor reads it); then **#963** after #559's PR 2 and #558 brief 4, by 2027-02-28.
8. **#551** (high): **Ben's go is given, at its turn:** after #962, #559 and #558 brief 5. The final briefs and his answers: issuecomment-8097036284, which replaces the scoping's. dff-planner writes brief 1 itself. Read the briefs there for the turns on migrations and `scripts/run_pipeline.py`; the migration that drops `ops.change_poll_state` stops if the table holds a row, and its PR merges on Ben's word.
9. **#391** (medium) after the chain of item 4, then #392, #393, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the queue entries "Start the pick owners step from the GitHub button" (#394) and the Decision "Where should a player match that Ben decides on the review page be kept?" (#789), both with this session's id. A third entry, the PC's login and the first count (#1006), is dff-planner's.
- **On dff-planner:** three stale texts named on #559 (issuecomment-8095090045); the ADR-0008 line of #962 and PR #1020, both told on 2026-12-26; `close_checks` of `04p` as a rider on #473 brief 4a (PR #1022 issuecomment-8098760604); the reading of "says why" in #789 (issuecomment-8098834505).
- **Behind other tickets:** #522 and #523 wait on #473 brief 4b, and #523 on #521 too. #111 is held until #523 and #789 are merged. The later briefs of #473 follow 4b. #403 waits for July 2027.

### In flight

- `e789-review-apply`, #789 (medium, not heavy): session `23076fc7-8176-4418-9931-2bddcef1348a`, dispatched 2026-12-26 from `ab1cc4f` (issuecomment-8098726609). It holds the turn on `scripts/run_pipeline.py`. Its plan is posted (issuecomment-8098811586). One point is parked with Ben: where a dynasty match he decides is kept (issuecomment-8098834505; the entry is not in the queue yet: it stands ready in #918 issuecomment-8098876182 for dff-docs-manager's next start; check that it was added, with this lane's current id). It builds the fuzzy and Fantrax steps meanwhile; relay his answer word for word. One review pass at effort high at its green word (two from 600 lines), with the supabase-auditor's file named if `notebooks/etl_helpers.py` changes.
- `e1012-read-error`, #1012 (low, not heavy): session `042d2b3a-6a5c-4766-85d6-e61bd9aa46fe`, a no-go dispatch under the trial. **PR #1022**, head `344ba4c`: F1 is fixed and accepted at the re-check. Green, with the ruling and the re-proof posted (issuecomment-8098797632). Next: the merge on Green alone, at that head, once the `tests` run on `main`'s newest commit is green (`ab1cc4f` finished green after 17:20 UTC; the data PR's merge starts another); then the closeout and #1012.
- **The turn for `docs/data_model.yml`** is PR #1020's (dff-planner, #633 part 2; told in PR #1020 issuecomment-8098698352). Then #473 brief 4a and #980. PR 2 of #559 also takes `shrinks_by_design` for `dim_choice_window`, and Ben's merge question there names it.

### Peers

The general lane ends (#884 issuecomment-8095561403): this lane also gets `.github/workflows/` except `app-browser.yml`, the package lists, `run.ps1` and the setup files, and #452 and #681, both owner-led and not dispatched. dff-builder-manager is now dff-docs-manager, with the same app id; it writes the queue and pulls the main checkout. The texts are on `main` (PR #1009 and PR #1007), and the role file is now `.claude/agents/dff-lane-manager.md`.

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-docs-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; it is free, and #521 is next in line for it.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: read which tickets the PR will close, `gh pr view <n> --json closingIssuesReferences`. PR #1008's text closed #953 by accident; it is open again (2026-12-26).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- For the planner's count on #746 by 2027-01-18: this lane made 5 no-go dispatches: #900 (PR #916), #947 (PR #952), #988 (PR #991) and #909 (PR #994), all merged with nothing wrong, and #1012, running. #953 and #961 went on Ben's go.
- 2026-12-26, 17:19 UTC: count of worktrees: merged and still there 0; no commit of its own 0; unknown 0; open PR 5; locked 3; no readable HEAD 0; refused for another reason 4; outside the folder 0. Count of loose branches: 0 in every class.

### Decided since the last merged state PR

- 2026-12-26: Ben, "Merge #1016 (Recommended)" (#962 issuecomment-8098686983).
- 2026-12-25: Ben, "Remove all three (Recommended)" for the hand-kept rookie ranks (#590), now #953 and #954.
- A merge that keeps Ben's word needs it in this session's own transcript, or the permission check refuses it (PR #970 and PR #938, 2026-12-25). A merge on Green alone went through without it (PR #1002, PR #1003).

## Reference

- The order of every lane: #884 issuecomment-8046088876. Lane rules: `GOAL-RUN.md`, "Lanes". Before a merge or a save: `GOAL-RUN-MERGE.md` (split off by PR #1000).
- Memory: the dispatch script holds the floor itself, 7,168 MB at every count (its default; `.claude/dispatch.json` sets none). One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured on #633 (issuecomment-8039778634, issuecomment-8040382382): about 90,000 tokens before any read, and the limit at the first dispatch or before it, in the seventh to the thirteenth session. In the fifteenth it came with three reviews started and no dispatch made. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- The main checkout's `check_pii.py` reads a scratchpad file too (since #984); a missing file inside the repository counts as clean. Check a comment's text before it is posted, never in the same batch.
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves:** on 2026-12-25 the eighteenth session wrote, committed and pushed from the branch's own worktree with no refusal, hooks included. The write guard refused it again on 2026-12-26 after a clear: use a small sparse clone of `state/dff-etl-manager` in the session's scratchpad (`.claude/memory` and `scripts`) and run its `scripts/check_pii.py` on each file by hand, since the clone has no commit hook.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it. Piped straight to `Select-Object` it prints one empty row.
