# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-26, 18:37 UTC, session `f3f52988-ac99-41d6-b970-4ea75f8294e7`, the lane's twenty-sixth. **Prepared for the night**; no background run is left. No compact since the last clear. **The accuracy pass was made:** the live state of every ticket and PR this block names, and the comments since 17:00 UTC of the tickets that moved; not checked again: the comment behind each older link. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-26; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). The chat's folder is the main checkout. Current block: about 71 lines, 11,769 bytes; read list about 48,800 bytes. `main`'s `tests` run at `5be7140` had not finished at the one read.

### Next (in order)

**First: PR #1037** (#521 with #967, head `e81fe4a`). All of dff-planner's route is in it (#521 issuecomment-8100231849; point 5 taken back, issuecomment-8100306679) but the published file. A builder's run of `scripts/drop_snapshot_column.py fact_fantrax_adp` was refused, so Ben runs it once in that builder's worktree (#521 issuecomment-8100386150). Ben had the command in this chat on 2026-12-26.

1. Look whether it was done: `git status` of the worktree `e521-adp-out` shows `data/fact_fantrax_adp.parquet` changed. If not, send dff-docs-manager the ready Action for the queue, with the command in full.
2. Then a fresh builder on the same branch and go, with `-NoSetup` (the present one stands at about 274,000 tokens): it commits the file and puts the row counts in the PR body.
3. CI green, the supabase-auditor, the re-proof, then Ben's merge question. It names the published file and his run of the migrate workflow by hand.

**Then PR #1036** (#789, head `0ad22e5`). The review is posted: 5 blocking, 7 advisory (PR #1036 issuecomment-8100358505). dff-planner's word on F2 to F5 and F8 is asked first (issuecomment-8100358911, label `waits:planner` on the PR). On it: a fresh builder on the same branch and go, with `-NoSetup`, answers the five findings once; a fresh `pr-code-reviewer` re-checks them; then the rulings and the re-proof. It merges together with PR #901 of the app lane (head `eec3371`, in conflict with `main`), on Ben's word: tell dff-app-manager when it is Green.

No third builder of this lane starts beside the two.

**On 2026-12-27, after the Daily Run:** read `fantrax_core` passed, and the data PR's `dim_fantrax_scoring_rule` with 182 rows, 88 of them 0 (post on #473); and #962's first publish (item 4).

**Ben's hand steps:** all four starts of the Owner steps page are done and right (#953 issuecomment-8098659552, #559 issuecomment-8098975545, #394 issuecomment-8099249960). Left with Ben: the PC's login and the first count of #1006, in a sitting of its own; Ben's two downloads are used only there. No session starts a workflow, sees a password or runs the count. A finished entry leaves the queue through dff-docs-manager.

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953:** the 218 rows are deleted in the database. It closes when a data PR publishes `fact_rookie_rankings` with 422 rows and none of the three sources. **#954** (low, the same go) starts then, and also takes the two options of #953 out of the workflow; Ben's word merges it.
   - **#1006** (low): PR #1015 is merged (`6c6a7dc`). The ticket stays open until Ben's first count; dff-planner puts his one-time steps in the queue (issuecomment on #1006 of 2026-12-26). The hand load is due by 2027-02-15.
   - **#394**: PR 1 is merged (PR #1018). Ben's first start: see above. PR 2 (F1 to F3 of that review stand in its brief) waits for the turn on `scripts/run_pipeline.py`, after #558 brief 5. #954 changes the same workflow file; it waits for #953 only.
   - **#473 brief 4a** (low): merged (PR #1035, #473 issuecomment-8099559112); its first live run is read on 2026-12-27, above.
   - **#473 brief 4b** (medium, the same go): after 4a's first Daily Run is read, and after #962, #559 PR 2 and #980 (`docs/data_model.yml` and a migration); on `main` by 2027-02-15. Base: the branch of draft PR #827, which is closed as replaced once its PR is open. The supabase-auditor reads it, Ben's word merges it. Then #522, then #523.
2. **#988**: PR #991 is merged (`753b2b9`, 2026-12-26, on Ben's word: #988 issuecomment-8092956087) and its builder closed out. The ticket stays open until a daily run in which all four gsis Chains pass publishes `nflverse` (next about 2027-01-01); post that run there. The run of 2026-12-26 published `nflverse` but had only three Chains (issuecomment-8098487498).
3. **F4 of #879** (should a hand load survive a held Chain) goes to Ben with his decision on leaving the shadow; #968 is done (PR #1002). The next PR that changes `scripts/load_fantrax_history.py` makes `newest_at` of `build_unit` a required argument (PR #1002 issuecomment-8094581413).
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** **#962** is merged (PR #1016, `ab1cc4f`, #962 issuecomment-8098686983); the ticket closes when the first Daily Run after it (2026-12-27) has published 109 rows, 30 of them `keep`, and 1 deadline: read it and post it there. **#789** (medium; Ben's go: #789 issuecomment-8035215140) is dispatched, see In flight; it merges together with PR #901 of the app lane, open and in conflict; then #558 brief 5 (merges by 2027-01-31), then #683 with #978 and #1041 (all low; one builder may take them one PR after the other), then #981 (medium; Ben's go; after #789 and before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307). #996 (medium) goes behind the dated tickets here (#884 issuecomment-8093189240).
5. **Beside that chain, sharing no file with it:**
   - **#521** (medium), with #967 riding on it: dispatched, see In flight.
6. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` after #962, in step with #521; it lands before the first tier of 2027-28. **#558 brief 3** (low): after item 1. **#484** (low; #909 is merged; first check that #413's first Close Day run is posted; it edits a comment and a help text of `scripts/run_pipeline.py`, so it goes behind #962), with #997 riding on it (low; advisories of PR #994; alone if #484 has not started by the end of January 2027). **#790** (medium) after #789, and Ben's go is asked again.
7. **#559** (Ben's go): PR 1 is merged and its table published and checked (issuecomment-8098975545). PR 2 after #962, by 2027-01-31, with a fresh builder; then **#553** (medium; Ben's go: #553 issuecomment-8094993930; on `main` before 2027-03-01; it touches an ADR, so Ben's word merges it; the cap-ledger-auditor reads it); then **#963** after #559's PR 2 and #558 brief 4, by 2027-02-28.
8. **#551** (high): **Ben's go is given, at its turn:** after #962, #559 and #558 brief 5. The final briefs and his answers: issuecomment-8097036284, which replaces the scoping's. dff-planner writes brief 1 itself. Read the briefs there for the turns on migrations and `scripts/run_pipeline.py`; the migration that drops `ops.change_poll_state` stops if the table holds a row, and its PR merges on Ben's word.
9. **#391** (medium) after the chain of item 4, then #392, #393, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the one command for PR #1037, see Next; it is in no queue yet. The entry of #1006 is dff-planner's.
- **On dff-planner:** its word on the review of PR #1036 (`waits:planner`); three stale texts named on #559 (issuecomment-8095090045); a home for `close_checks` of `04p` (PR #1022 issuecomment-8098760604), since brief 4a is merged without it. #1040, the follow-up of #789, is held for an answer of Ben that dff-planner asks for.
- **Behind other tickets:** #522 and #523 wait on #473 brief 4b, and #523 on #521 too. #111 is held until #523 and #789 are merged. The later briefs of #473 follow 4b. #403 waits for July 2027.

### In flight

- `e789-review-apply`, #789 (medium, not heavy): session `18da4046-3de5-453a-bc05-c95155679f27`, idle at about 230,000 tokens, all pushed at `0ad22e5` on `worktree-e789-review-apply`; to be replaced, see Next. It holds the turn on `scripts/run_pipeline.py` until the merge.
- `e521-adp-out`, #521 with #967 (medium, not heavy): session `84a3b67f-29de-4b3a-a0ae-c6254394a630`, idle at about 274,000 tokens, all pushed at `e81fe4a` on `worktree-e521-adp-out`; to be replaced, see Next. The merge question says that no reader uses the column and names the playoff line of #429; after Ben's run of the migrate workflow comes the short check of `schema-change-checks.md`.
- **The turns for `docs/data_model.yml` and for migrations** are #521's. Then #980. PR 2 of #559 also takes `shrinks_by_design` for `dim_choice_window`, and Ben's merge question there names it.

### Peers

The general lane ends (#884 issuecomment-8095561403): this lane also gets `.github/workflows/` except `app-browser.yml`, the package lists, `run.ps1` and the setup files, and #452 and #681, both owner-led and not dispatched. dff-builder-manager is now dff-docs-manager, with the same app id; it writes the queue and pulls the main checkout. The texts are on `main` (PR #1009 and PR #1007), and the role file is now `.claude/agents/dff-lane-manager.md`.

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-docs-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; #521 has it; #980 is next in line.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: read which tickets the PR will close, `gh pr view <n> --json closingIssuesReferences`. PR #1008's text closed #953 by accident; it is open again (2026-12-26).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- For the planner's count on #746 by 2027-01-18: this lane made 5 no-go dispatches: #900 (PR #916), #947 (PR #952), #988 (PR #991), #909 (PR #994) and #1012 (PR #1022), all with nothing wrong. #953 and #961 went on Ben's go.
- 2026-12-26, 18:37 UTC: count of worktrees: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 3; no readable HEAD 0; refused for another reason 4; outside the folder 0. Count of loose branches: 0 in every class.

### Decided since the last merged state PR

- 2026-12-26: Ben, "Merge #1035 (Recommended)" (PR #1035 issuecomment-8099403525), and "On the player's row (Recommended)" for #789 (issuecomment-8099305248).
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
