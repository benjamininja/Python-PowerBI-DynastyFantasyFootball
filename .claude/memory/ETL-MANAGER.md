# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-27, 17:18 UTC, session `b414f2e1-3543-48b2-a985-01c024f07c90`, the lane's thirty-second. **Prepared for a clear** at about 302,000 tokens; the wait for the Daily Run was ended, so no background run is left. No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-27; it carries over dff-planner's resets (`session-rules`, `references/reset.md`), as it did for this start. The chat's folder is the main checkout. Current block: 82 lines, about 15,700 bytes; read list about 52,000 bytes. `main` is at `091d1d6` (PR #1078), its `tests` run green. The Daily Run of 2026-12-27 had not started at 17:12 UTC.

### Next (in order)

**First: PR #1062 (#559 PR 2)** at `5df6a93`: F14 to F18 are built as dff-planner ruled (issuecomment-8125164163: two memory columns, `contract_was` and `salary_was`, the migration generated again) and pushed by the manager's route (#559 issuecomment-8125512196). At 17:12 UTC every check but `storage-pg` had passed, and the builder's answer was still to come; its message may have come after this save, so look at the PR. Then: a fresh reviewer (effort high, `mrp-dff-code-review`, the cap-ledger-auditor's and the supabase-auditor's files) reads `git diff 8136a7e 5df6a93` without what the merge of `main` brought, against that ruling, and nothing else; the re-proof, with `validate` at the head; Ben's merge word by button. The question names the migration, that `dim_choice_window` leaves the shrink Gate, that the next Daily Run publishes the table's first rows, and the "Check by hand" rows. After the first run: the counts on #559, the new one included (copies with a stored choice of their own team and a label other than `FA`).

**#1076** (low, a hook pin): parked (its newest comment). The builder may not edit `.pre-commit-config.yaml`, as on #1029, so Ben changes the line with one command from his queue. When the entry is done: read the diff in `e1076-hook-pin`'s checkout (that one line, nothing else), send the builder on (commit, proof, PR), then the review. A hook is a gate: Ben's word merges it, so ask it by button together with PR #1062 if both are ready.

**#558 brief 3** (low): PR #1083 at `935fc42`, `tests` red, **parked with dff-planner** (`waits:planner`; the question: #558 issuecomment-8125897260): what `02e` does with an empty `dim_scoring_period`. The manager and the builder advise to keep the raise and give the shared store of `tests/test_load_fantrax_history.py` periods. On the answer: send `e558-replay-season` on; when green, the cap-ledger-auditor reads it, then the re-proof. **It merges from 2027-01-08, or sooner on Ben's word** (#558 issuecomment-8125642754): the brief says when Green, but the option Ben chose on 2026-12-23 names that date. Ask Ben by button together with the next merge question.

**PR #1067 (#1060): two start times.** Green, reviewed, no breach, the re-proof is posted. **Ben's word is given for `7dcafe2`** (button in this chat, 16:09 UTC; PR #1067 issuecomment-8124632951). Merge once the Daily Run of 2026-12-27 has started (look with `gh run list --workflow etl-daily.yml --limit 1`; no wait is running), and not between 05:47 and 11:17 UTC. Then the closeout of `e1060-daily-start`.

**After the first Daily Run that holds the three new apply steps** (`03z_apply_fuzzy_review`, `04z_apply_review`, `04h_apply_review`): read that each passed and that its Chain published, and post it on #789. Post its counts per list on #1057 too: 36 applied and 7 left open are expected for the new rookie names (#1057 issuecomment-8125351319), and dff-planner then closes it. The dynasty list's count tells whether dff-planner asks Ben for #1045 now (#884 issuecomment-8123246224).

**After the first daily run that applied a dynasty decision:** post the count of corrected ranking rows on #1040. Two weeks after the merge of PR #1067 the manager posts the start times on #1060.

**After #559 PR 2,** which is first on `scripts/run_pipeline.py` and on migrations (dff-planner's order of 2026-12-27: #884 issuecomment-8120512475): #558 brief 5 (its questions are answered: #558 issuecomment-8124511536, with the packet issuecomment-8124180398), then item 4 as it stands. **#980** goes beside #558 brief 5; it adds no migration and waits for #559 PR 2 only on `docs/data_model.yml`.

**On 2026-12-27, after the Daily Run:** read `fantrax_core` passed, and the data PR's `dim_fantrax_scoring_rule` with 182 rows, 88 of them 0 (post on #473); and #962's first publish (item 4).

**Ben's hand steps:** all four starts of the Owner steps page are done and right (#953 issuecomment-8098659552, #559 issuecomment-8098975545, #394 issuecomment-8099249960). Left with Ben: the PC's login and the first count of #1006, in a sitting of its own; Ben's two downloads are used only there. No session starts a workflow, sees a password or runs the count. A finished entry leaves the queue through dff-docs-manager.

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953:** the 218 rows are deleted in the database. It closes when a data PR publishes `fact_rookie_rankings` with 422 rows and none of the three sources. **#954** (low, the same go) starts then, and also takes the two options of #953 out of the workflow; Ben's word merges it.
   - **#1006** (low): PR #1015 is merged (`6c6a7dc`). The ticket stays open until Ben's first count; dff-planner puts his one-time steps in the queue (issuecomment on #1006 of 2026-12-26). The hand load is due by 2027-02-15.
   - **#394**: PR 1 is merged (PR #1018). Ben's first start: see above. PR 2 (F1 to F3 of that review stand in its brief) waits for the turn on `scripts/run_pipeline.py`, after #558 brief 5. #954 changes the same workflow file; it waits for #953 only.
   - **#473 brief 4a** (low): merged (PR #1035, #473 issuecomment-8099559112); its first live run is read on 2026-12-27, above.
   - **#1056** (medium; brief 4b of #473, a ticket of its own since 2026-12-27, with the same text and Ben's go: #473 issuecomment-8097917533): after 4a's first Daily Run is read, and after #962, #559 PR 2 and #980 (`docs/data_model.yml` and a migration); on `main` by 2027-02-15. Base: the branch of draft PR #827, which is closed as replaced once its PR is open. The supabase-auditor reads it, Ben's word merges it. Then #522, then #523.
2. **#988**: PR #991 is merged (`753b2b9`, 2026-12-26, on Ben's word: #988 issuecomment-8092956087) and its builder closed out. The ticket stays open until a daily run in which all four gsis Chains pass publishes `nflverse` (next about 2027-01-01); post that run there. The run of 2026-12-26 published `nflverse` but had only three Chains (issuecomment-8098487498).
3. **F4 of #879** (should a hand load survive a held Chain) goes to Ben with his decision on leaving the shadow; #968 is done (PR #1002). The next PR that changes `scripts/load_fantrax_history.py` makes `newest_at` of `build_unit` a required argument (PR #1002 issuecomment-8094581413).
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** **#962** is merged (PR #1016, `ab1cc4f`, #962 issuecomment-8098686983); the ticket closes when the first Daily Run after it (2026-12-27) has published 109 rows, 30 of them `keep`, and 1 deadline: read it and post it there. **#789** is merged (PR #1036); #559 PR 2 is at work, then #558 brief 5 (merges from 2027-01-08 and by 2027-01-31), then #683 with #978 and #1041 (all low; one builder may take them one PR after the other), then #981 (medium; Ben's go; after #789 and before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307). #996 (medium) goes behind the dated tickets here (#884 issuecomment-8093189240).
5. **Beside that chain, sharing no file with it:** nothing is left (#521 is closed: issuecomment-8120669239).
6. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` after #962, in step with #521; it lands before the first tier of 2027-28. **#558 brief 3** is at work (above). **#484** (low; #909 is merged; first check that #413's first Close Day run is posted; it edits a comment and a help text of `scripts/run_pipeline.py`, so it goes behind #962), with #997 riding on it (low; advisories of PR #994; alone if #484 has not started by the end of January 2027). **#790** (medium; rewritten 2026-12-27) has no go until #1040 is live; then Ben is asked again. **#1045** (medium: F6, F7 and F12 of PR #1036) waits for Ben's go alone, which dff-planner asks; its body holds PR #1064's two advisories; #1045 before #484 when both are free. **#592** (low, not heavy) after #962's first Daily Run has published `dim_choice_window` and #559 PR 2, #553 and #980 are merged; never beside #1056, which goes first; on `main` before 2027-03-01; no go needed up to 2027-01-18 (both: #884 issuecomment-8123246224).
7. **#559** (Ben's go): PR 1 is merged and its table published and checked (issuecomment-8098975545). PR 2 after #962, by 2027-01-31, with a fresh builder; then **#553** (medium; Ben's go: #553 issuecomment-8094993930; on `main` before 2027-03-01; it touches an ADR, so Ben's word merges it; the cap-ledger-auditor reads it); then **#963** after #559's PR 2 and #558 brief 4, by 2027-02-28.
8. **#551** (high): **Ben's go is given.** Brief 2 is merged (PR #1070, `4563c66`). Brief 5 has its new text (#551 issuecomment-8124696566); briefs 3 and 4 have added lines (issuecomment-8124511534, and for brief 4 issuecomment-8124975929); 7 stands. Briefs 3 to 5 at their turn, after #962, #559 and #558 brief 5; brief 7 in any free migration turn. The final briefs and his answers: issuecomment-8097036284, which replaces the scoping's. dff-planner writes brief 1 itself. Read the briefs there for the turns on migrations and `scripts/run_pipeline.py`; the migration that drops `ops.change_poll_state` stops if the table holds a row, and its PR merges on Ben's word.
9. **#391** (medium) after the chain of item 4, then #392, #393, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** "Move the pin of the check-in-hygiene hook with one command" (#1076), sent to dff-docs-manager for the queue, `Session:` `b414f2e1-3543-48b2-a985-01c024f07c90`. The entry of #1006 is dff-planner's. GitHub starts the daily run 2 to 22 hours late (#1060), so no check that waits for a Daily Run counts on an hour.
- **On dff-planner:** the empty `dim_scoring_period` of PR #1083 (#558 issuecomment-8125897260); a home for `close_checks` of `04p` (PR #1022 issuecomment-8098760604), since brief 4a is merged without it.
- **Behind other tickets:** #522 and #523 wait on #1056, and #523 on #521 too. #111 is held until #523 and #789 are merged. The later briefs of #473 follow #1056. #403 waits for July 2027.

### In flight

- **`e559-rollover`,** session `fcc72779-9413-4f28-a812-814046b461de`, the third on this branch: PR #1062, medium, dispatched 2026-12-27, 16:54 UTC; at work on its answer. It holds the turns on `scripts/run_pipeline.py`, on `docs/data_model.yml` and on migrations until the merge.
- **`e1060-daily-start`,** session `3cd34b4c-5ca4-4f30-ad56-b3df9ab8f887`, PR #1067, low; done, and no longer in the list of running sessions. Its worktree waits for the closeout.
- **`e558-replay-season`,** session `a2f2df49-988d-4802-b8bc-62319adafa36`: PR #1083, #558 brief 3, low, dispatched 2026-12-27, 16:59 UTC; idle, parked with dff-planner.
- **`e1076-hook-pin`,** session `bb244b2d-c3a0-44a6-a157-128ae63ef9f8`: #1076, low, dispatched 2026-12-27, 16:50 UTC, with no separate go (the trial); idle, parked on Ben's step.
- `CONTEXT.md` is now `GLOSSARY.md` (PR #1047, `0395abc`). `tests.yml` is free again (PR #1048, `9fcad55`); its `checks` job now also runs `tests/test_public_texts.py`, which goes red on a PR that makes a fact in `README.md` or `CONTRIBUTING.md` untrue.

### Peers

The general lane ends (#884 issuecomment-8095561403): this lane also gets `.github/workflows/` except `app-browser.yml`, the package lists, `run.ps1` and the setup files, and #452 and #681, both owner-led and not dispatched. dff-builder-manager is now dff-docs-manager, with the same app id; it writes the queue and pulls the main checkout. The texts are on `main` (PR #1009 and PR #1007), and the role file is now `.claude/agents/dff-lane-manager.md`.

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-docs-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: read which tickets the PR will close, `gh pr view <n> --json closingIssuesReferences`. PR #1008's text closed #953 by accident; it is open again (2026-12-26).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule), and one line has gone to dff-docs-manager, dff-app-manager and dff-planner to hold theirs. On 2026-12-27 two merges of other sessions landed first and PR #1036 waited two more runs.
- At a dispatch the card moves to In Progress on board 2: `python <central checkout>/tools/board.py status @me 2 <issue URL> --to "In Progress"`.
- For the planner's count on #746 by 2027-01-18: this lane made 6 no-go dispatches: #900 (PR #916), #947 (PR #952), #988 (PR #991), #909 (PR #994) and #1012 (PR #1022), all with nothing wrong, and #1076 (parked on a step by Ben's hand that the brief did not name). #953 and #961 went on Ben's go.
- 2026-12-27, 17:12 UTC: count of worktrees: merged and still there 0; no commit of its own 0; unknown 0; open PR 3; locked 5; no readable HEAD 0; refused for another reason 3; outside the folder 0. Count of loose branches: merged 1 (not this lane's; dff-docs-manager sweeps), 0 in every other class.

### Decided since the last merged state PR

- 2026-12-27: Ben, "Merge #1067", at `7dcafe2`, once the Daily Run of that day has started.
- 2026-12-27: Ben, "Merge #1064" (PR #1064 issuecomment-8123459159).
- 2026-12-27: Ben, "Merge #1036 now (Recommended)" (PR #1036 issuecomment-8122010547).
- 2026-12-27: Ben, "Show it the next day": #1040 is built (#1040 issuecomment-8120308642).
- 2026-12-27: Ben, "Merge #1037 (Recommended)" (PR #1037 issuecomment-8120272531): the playoff line of #429 does not hold #521.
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
- **State saves:** on 2026-12-25 and 2026-12-27 a session wrote, committed and pushed from the branch's own worktree with no refusal, hooks included. If the write guard refuses it (2026-12-26, after a clear), use a small sparse clone of `state/dff-etl-manager` (`.claude/memory` and `scripts`) and run its `scripts/check_pii.py` on each file by hand, since the clone has no commit hook.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it. Piped straight to `Select-Object` it prints one empty row.
