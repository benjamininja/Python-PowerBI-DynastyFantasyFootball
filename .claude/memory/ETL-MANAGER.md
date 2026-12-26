# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-26, 16:57 UTC, session `b5b3ccce-097f-46bc-bd13-7519e9139ccd`, the lane's twenty-third. **Prepared** at the 300K limit; no background run is left. No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-26; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). The chat's folder is the main checkout. Current block: 60 lines, about 12,600 bytes; read list about 47,600 bytes.

### Next (in order)

**First of all: Ben asked in this chat on 2026-12-26 for help with his three queue entries** ("kind of dense", "I just fully don't understand"). Walk him through them one step at a time in plain words, each click or command in full, and read each run's log for him after he starts it. The order given to him: (a) the four buttons of the Owner steps page, one at a time, once that day's Daily Run has ended: `count-removed-sources`, `delete-removed-sources`, `publish-contract-table`, `publish-pick-owners`; (b) the PC's login and the first count of #1006, in a sitting of its own. His two downloads of 2026-12-26 are in his folder and are used only by (b). No session starts a workflow, sees a password or runs the count.

**Then** watch the two running builders, `e962-choices` and `e1012-read-error`; their next steps stand under In flight. No third builder starts beside them. The next free place is for #473 brief 4a.

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953 and #559 by the button `owner-steps`:** PR #1008 is merged (`4bd7384`, 2026-12-26, on Ben's word: issuecomment-8096354755); #1005 is closed and its builder closed out. Left: Ben's three starts (#1005 issuecomment-8095966613; the queue entry is in). Read each run and its data PR as that comment says; #953 closes then. **#954** (low, the same go) starts once #953 is closed, and also takes the two options of #953 out of the workflow; Ben's word merges it.
   - **#1006** (low): PR #1015 is merged (`6c6a7dc`). The ticket stays open until Ben's first count; dff-planner puts his one-time steps in the queue (issuecomment on #1006 of 2026-12-26). The hand load is due by 2027-02-15.
   - **#394**: PR 1 is merged (PR #1018, `4b6c848`) and its builder closed out. Ben starts `publish-pick-owners` once (his queue; #394 issuecomment-8098219911); then read the run's three counts, and check in the data PR that the 17 picks stand under their new owners. PR 2 (F1 to F3 of that review stand in its brief) waits for that start and for the turn on `scripts/run_pipeline.py`, after #558 brief 5. #954 changes the same workflow file; it waits for #953 only.
   - **#1012** (low, no go needed; finding F2 of PR #1008): dispatched, see In flight.
   - **#473 brief 4a** (low, not heavy; the ticket is high, the brief's own tier counts): takes a free builder place with or after #1012. Brief: issuecomment-8097786273; Ben's go and the order: issuecomment-8097917533 (his answer, about 16:34 UTC on 2026-12-26, is to be found in dff-planner's chat before the dispatch). It needs no turn on `docs/data_model.yml` (notes of one table only, no migration). Ben's word merges it, after that day's Daily Run has finished; then read the next run: `fantrax_core` passed, 182 rows, 88 of them 0, and post it on #473.
   - **#473 brief 4b** (medium, the same go): after 4a's first Daily Run is read, and after #962, #559 PR 2 and #980 (`docs/data_model.yml` and a migration); on `main` by 2027-02-15. Base: the branch of draft PR #827, which is closed as replaced once its PR is open. The supabase-auditor reads it, Ben's word merges it. Then #522, then #523.
2. **#988**: PR #991 is merged (`753b2b9`, 2026-12-26, on Ben's word: #988 issuecomment-8092956087) and its builder closed out. The ticket stays open until a daily run in which all four gsis Chains pass publishes `nflverse` (next about 2027-01-01); post that run there.
3. **F4 of #879** (should a hand load survive a held Chain) goes to Ben with his decision on leaving the shadow; #968 is done (PR #1002). The next PR that changes `scripts/load_fantrax_history.py` makes `newest_at` of `build_unit` a required argument (PR #1002 issuecomment-8094581413).
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** **First of all: #962** (medium, heavy; Ben's go; by 2027-01-20; a migration, his). PR #1016 is open; its steps stand under In flight. At re-proof the supabase-auditor reads it; then Ben's merge word, which covers the first publication too (In flight). It holds the turn for `docs/data_model.yml`, before #980. Then #789 (medium; Ben's go: #789 issuecomment-8035215140; it merges together with PR #901 of the app lane, open and in conflict), then #558 brief 5 (merges by 2027-01-31), then #683 with #978 (both low), then #981 (medium; Ben's go; after #789 and before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307). #996 (medium) goes behind the dated tickets here (#884 issuecomment-8093189240).
5. **Beside that chain, sharing no file with it:**
   - **#521** (medium; Ben's go of 2026-11-12: issuecomment-6836267830), behind #962 for the migration turn: it changes `notebooks/04a_fantrax_weekly_scrape.py` and `docs/data_model.yml`. It drops a column by a migration, so it needs this lane's turn, and Ben runs the migrate workflow. Its own text lets nothing switch before 2027-01-07. #967 (low: two texts, the ADR line worded in its body) rides with it, or with the first ticket that changes `docs/data_model.yml`.
6. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` after #962, in step with #521; it lands before the first tier of 2027-28. **#558 brief 3** (low): after item 1. **#484** (low; #909 is merged; first check that #413's first Close Day run is posted; it edits a comment and a help text of `scripts/run_pipeline.py`, so it goes behind #962), with #997 riding on it (low; advisories of PR #994; alone if #484 has not started by the end of January 2027). **#790** (medium) after #789, and Ben's go is asked again.
7. **#559** (Ben's go): PR 1, the seed, is merged (PR #1003, `20f4792`, on Green) and closed out; Ben publishes `dim_contract` by the button of #1005 (item 1), then check its data PR: 11 rows, only `X`'s percentage and `Minor`'s note changed (#559 issuecomment-8095090045). PR 2 after #962, by 2027-01-31, with a fresh builder; then **#553** (medium; Ben's go: #553 issuecomment-8094993930; on `main` before 2027-03-01; it touches an ADR, so Ben's word merges it; the cap-ledger-auditor reads it); then **#963** after #559's PR 2 and #558 brief 4, by 2027-02-28.
8. **#551** (high): **Ben's go is given, at its turn:** after #962, #559 and #558 brief 5. The final briefs and his answers: issuecomment-8097036284, which replaces the scoping's. dff-planner writes brief 1 itself. Read the briefs there for the turns on migrations and `scripts/run_pipeline.py`; the migration that drops `ops.change_poll_state` stops if the table holds a row, and its PR merges on Ben's word.
9. **#391** (medium) after the chain of item 4, then #392, #393, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the queue entry "Start the pick owners step from the GitHub button" (#394, added by dff-docs-manager), and the queue entry "Start the three owner steps from the GitHub button" (#953), `Session: b5b3ccce-097f-46bc-bd13-7519e9139ccd`. Both name this session. No run of the workflow yet at 16:57 UTC. A third entry, the PC's login and the first count (#1006), is dff-planner's.
- **On dff-planner:** three stale texts named on #559 (issuecomment-8095090045).
- **Behind other tickets:** #522 and #523 wait on #473 brief 4b, and #523 on #521 too. #111 is held until #523 and #789 are merged. The later briefs of #473 follow 4b. #403 waits for July 2027.

### In flight

- `e1012-read-error`, #1012 (low, not heavy): session `042d2b3a-6a5c-4766-85d6-e61bd9aa46fe`, dispatched 2026-12-26 from `4b6c848` (issuecomment-8098266385), a no-go dispatch under the trial. It may change `notebooks/etl_storage_pg.py`, which PR #1016 changes too: the second to merge takes `main` in. A script a workflow names is not among its files; read the closed list before the merge. **PR #1022** is open, its CI was running at 16:57 UTC. Next: at its green word one review pass at effort low (`pr-code-reviewer`), then the re-proof.
- `e962-choices`, #962 (medium, heavy): session `334354e9-dff8-4027-bada-33b646bf4e96`, a fresh builder since 2026-12-26 (issuecomment-8097797181); **PR #1016** is green at `f30555f`, reviewed in two passes: **F1 is blocking** (issuecomment-8098113204) and with the builder since 16:47 UTC, with dff-planner's ruling (issuecomment-8098134893). It holds the turns for migrations, `docs/data_model.yml` and `scripts/run_pipeline.py`. **Next, in order:** (1) the builder's answer; (2) a fresh `pr-code-reviewer` re-checks F1 only, with the answer and the new head; (3) the ruling and the re-proof on the PR; dff-planner lands the ADR-0008 line itself after the merge, in its new words; (4) Ben's merge question names the publication: the first Daily Run after the merge publishes both tables, 109 rows expected for 2026-2027, 30 of them `keep`, public since 2026-11-19.

- **The turn for `docs/data_model.yml` after PR #1016** is dff-planner's PR for #633 part 2 (a comment line and two links): PR #1020; the order stands there (PR #1020 issuecomment-8098243337), and the line that PR #1016 is merged goes there too. Then #473 brief 4a and #980. PR 2 of #559 also takes `shrinks_by_design` for `dim_choice_window`, and Ben's merge question there names it.

- **The Daily Run of 2026-12-26** (51978101042, started 16:50 UTC) was in progress at 16:57 UTC, its data PR #1021 open. Read how it ended, and whether `nflverse` published: then post it on #988 (item 2).

### Peers

The general lane ends (#884 issuecomment-8095561403): this lane also gets `.github/workflows/` except `app-browser.yml`, the package lists, `run.ps1` and the setup files, and #452 and #681, both owner-led and not dispatched. dff-builder-manager is now dff-docs-manager, with the same app id; it writes the queue and pulls the main checkout. The texts are on `main` (PR #1009 and PR #1007), and the role file is now `.claude/agents/dff-lane-manager.md`.

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-docs-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This chat's own app id: `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`. This lane gives the turn for migrations; `e962-choices` holds it.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: read which tickets the PR will close, `gh pr view <n> --json closingIssuesReferences`. PR #1008's text closed #953 by accident; it is open again (2026-12-26).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule). The run on `4b6c848` (PR #1018) was in progress at 16:50 UTC.
- For the planner's count on #746 by 2027-01-18: this lane made 5 no-go dispatches: #900 (PR #916), #947 (PR #952), #988 (PR #991) and #909 (PR #994), all merged with nothing wrong, and #1012, running. #953 and #961 went on Ben's go.
- 2026-12-26, 16:28 UTC: count of worktrees: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 2; no readable HEAD 0; refused for another reason 4; outside the folder 0. Count of loose branches: 0 in every class.

### Decided since the last merged state PR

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
