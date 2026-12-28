# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-28, 17:55 UTC, session `1da7d522-e14f-4f24-a6ee-b1b39a45246a`, the lane's thirty-seventh, reset by dff-planner. **At work, not prepared.** No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-27; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). The chat's folder is the main checkout. `main` is at `bf30182` (PR #1101).

### Next (in order)

**First: finish #551 brief 7.** PR #1101 is merged (`bf30182`, Ben's word: PR #1101 issuecomment-8159090813). Its migration waits for Ben's approval of the `apply-held` job: https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/actions/runs/52351316695 . After it: the advisors, compared with the read in that comment; the short check of `schema-change-checks.md` on #551; `main`'s `tests` on `bf30182`; and, once dff-docs-manager has pulled, the closeout of `e551-poll-state` (its session has ended; the lock is stale).

**Second: PR #1100** (#558 brief 5). CI at `683a3b1` is red on 3 tests of `tests/test_contract_post.py`: their stubs run `main()` with no `04p`, which ruling A makes red. A fresh `e558-season-hold` changes the stubs (#558 issuecomment-8158974134). At its new Green head: a fresh `pr-code-reviewer` (effort high) for F1, F2, F3 (findings: PR #1100 issuecomment-8150684402; ruling: issuecomment-8150908156; answer: issuecomment-8151262561) and the lines changed since `2aa8ad9`; one line to dff-planner, since that test file is not in the brief; the rulings in one table on the PR; the re-proof. It waits for 2027-01-08 and Ben's word, and holds `scripts/run_pipeline.py` until its review is done.

**Third: PR #1104** (#1099, low, no go), open at `a80669b`: when its builder reports it Green, the review by the ruleset, the re-proof, and Ben's word, since it changes `docs/reference/data-model.md`, which is not on the closed list. **Then #980** (medium; Ben's go), which changes that file too. Its brief keeps the builder off the files of PR #1100, `notebooks/etl_checks.py` among them; line 542 there words the reinvestment charge.

A builder's idle session holds its worktree's lock: `claude stop <short id>`, the closeout with `--apply`, then `claude rm <short id>`.

**#953:** the way through is on `main` (#1090, PR #1091, `b280f11`). Left are Ben's two starts, in one sitting, after a Daily Run has ended: `owner-steps` with `delete-removed-sources`, then at once `etl-daily` with `accept_shrink` set to `fact_rookie_rankings` (#953 issuecomment-8127306095); they are in the queue since 2026-12-28. Then read the published table: none of the three sources, every other source with the rows it had. #953 closes on that, and #954 starts.

**The Daily Run of 2026-12-28** (52319596387) was green, every Chain published, and its counts are posted:

- **#1079** (issuecomment-8158974170): the 6 rows are gone. Left: the count of `03b`'s repair of the draft year (3 expected) after the next Close Day; then the ticket closes.
- **#1057** (issuecomment-8158974210): 42 applied, 36 of them again; one row stays open until a commissioner decides it anew. dff-planner closes the ticket.
- **#559** (issuecomment-8158974253): the first `fact_rollover_label` is right, 1,127 rows; nothing left in this lane, dff-planner closes it.
- The dynasty list again had no decision (0 applied), so nothing is known yet for #1045 (#884 issuecomment-8123246224).

**After the first daily run that applied a dynasty decision:** post the count of corrected ranking rows on #1040. On or after 2027-01-10 the manager posts the start times on #1060.

**`docs/data_model.yml` and migrations are free once the `apply-held` job of PR #1101 has ended; #980 is next there.** `scripts/run_pipeline.py` is held by #558 brief 5. In dff-planner's order (#884 issuecomment-8120512475): **#558 brief 5** has the turn and is in its review round (#558 issuecomment-8149017231; it merges from 2027-01-08 and by 2027-01-31). **Once its PR is Green, reviewed and only waits for that day, the turn passes to #683, then #978** (one builder, one PR after the other; Ben's word merges each; #884 issuecomment-8149144881); not if that PR is not Green by 2027-01-04. Brief 5's PR then takes `main` in and is re-proved before its merge question. Then item 4 as it stands. **#980** goes beside #558 brief 5; it adds no migration.

**Ben's hand steps:** the two starts of #953 (above), and the PC's login and the first count of #1006, in a sitting of its own; Ben's two downloads are used only there. No session starts a workflow, sees a password or runs the count. A finished entry leaves the queue through dff-docs-manager.

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953:** see above. **#954** (low, the same go) starts then, and also takes the two options of #953 out of the workflow; Ben's word merges it.
   - **#1006** (low): PR #1015 is merged (`6c6a7dc`). The ticket stays open until Ben's first count; dff-planner puts his one-time steps in the queue (issuecomment on #1006 of 2026-12-26). The hand load is due by 2027-02-15.
   - **#394**: PR 1 is merged (PR #1018). Ben's first start: see above. PR 2 (F1 to F3 of that review stand in its brief) waits for the turn on `scripts/run_pipeline.py`, after #558 brief 5. #954 changes the same workflow file; it waits for #953 only.
   - **#1056** (medium; brief 4b of #473, a ticket of its own since 2026-12-27, with the same text and Ben's go: #473 issuecomment-8097917533): after #980 (`docs/data_model.yml` and a migration); on `main` by 2027-02-15. Base: the branch of draft PR #827, which is closed as replaced once its PR is open. The supabase-auditor reads it, Ben's word merges it. Then #522, then #523.
2. **#988**: PR #991 is merged (`753b2b9`, 2026-12-26, on Ben's word: #988 issuecomment-8092956087) and its builder closed out. The ticket stays open until a daily run in which all four gsis Chains pass publishes `nflverse` (next about 2027-01-01); post that run there. The run of 2026-12-26 published `nflverse` but had only three Chains (issuecomment-8098487498).
3. **F4 of #879** (should a hand load survive a held Chain) goes to Ben with his decision on leaving the shadow; #968 is done (PR #1002). The next PR that changes `scripts/load_fantrax_history.py` makes `newest_at` of `build_unit` a required argument (PR #1002 issuecomment-8094581413).
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** next #558 brief 5 (merges from 2027-01-08 and by 2027-01-31), with #683 and #978 in its wait (above), then #1041 (low; it changes `02j`, as brief 5 does), then #981 (medium; Ben's go; before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307). #996 (medium) goes behind the dated tickets here (#884 issuecomment-8093189240).
5. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` after PR #1104; it lands before the first tier of 2027-28. **#484** (low; free to start, since the first Close Day run of #413 is posted: #413 issuecomment-8042843195; it edits a comment and a help text of `scripts/run_pipeline.py`, so it takes a turn there), with #997 riding on it (low; advisories of PR #994; alone if #484 has not started by the end of January 2027). **#790** (medium; rewritten 2026-12-27) has no go; #1040 is live since 2026-12-27, so dff-planner can ask Ben again. **#1045** (medium: F6, F7 and F12 of PR #1036) waits for Ben's go alone, which dff-planner asks; its body holds PR #1064's two advisories; #1045 before #484 when both are free. **#592** (low, not heavy) after #553 and #980 are merged; never beside #1056, which goes first; on `main` before 2027-03-01; no go needed up to 2027-01-18 (both: #884 issuecomment-8123246224); its body now also takes out `trade_deadline`.
6. **#559** (Ben's go): PR 1 is merged and its table published and checked (issuecomment-8098975545). PR 2 is merged and its migration checked; the ticket stays open for the first counts. **#553** may start at its turn (medium; Ben's go: #553 issuecomment-8094993930; on `main` before 2027-03-01; it touches an ADR, so Ben's word merges it; the cap-ledger-auditor reads it); then **#963**, by 2027-02-28.
7. **#551** (high): **Ben's go is given.** Brief 2 is merged (PR #1070, `4563c66`). Brief 5 has its new text (#551 issuecomment-8124696566); briefs 3 and 4 have added lines (issuecomment-8124511534, and for brief 4 issuecomment-8124975929); brief 7 waits for its merge word. Briefs 3 to 5 at their turn, after #558 brief 5. The final briefs and his answers: issuecomment-8097036284, which replaces the scoping's. dff-planner writes brief 1 itself. Read the briefs there for the turns on migrations and `scripts/run_pipeline.py`; the migration that drops `ops.change_poll_state` stops if the table holds a row, and its PR merges on Ben's word.
8. **#391** (medium) after the chain of item 4, then #392, #393, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the approval of the `apply-held` run of PR #1101 (queue entry sent to dff-docs-manager); the two starts of #953 and the entry of #1006, both dff-planner's entries. GitHub starts the daily run 2 to 22 hours late (#1060), so no check that waits for a Daily Run counts on an hour.
- **On dff-planner:** the close of #559 and #1057 (above).
- **Behind other tickets:** #522 and #523 wait on #1056. #111 is held until #523 is merged. The later briefs of #473 follow #1056. #403 waits for July 2027.

### In flight

- `e558-season-hold`, session `1c5bd483-0c4f-46bf-a5f3-cd4eb7c70439`: #558 brief 5, medium, the third builder on that branch (#558 issuecomment-8158974134). Branch `worktree-e558-season-hold`, PR #1100.
- `e551-poll-state`, session `e6d161d0-80c6-454f-98c4-ab1d5775829c`: #551 brief 7, merged (PR #1101, `bf30182`); waits for its closeout.
- `e1099-four-texts`, session `09972b46-796f-4f67-b289-e12e2aaecf78`: #1099, low, no go (#1099 issuecomment-8159028554). Branch `worktree-e1099-four-texts`, PR #1104.
- Open PRs of this lane: #1100, #1104 and draft PR #827 (item 1, #1056).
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
- For the planner's count on #746 by 2027-01-18: this lane made 10 no-go dispatches, the newest #1099 (PR #1104, open); #1087 (PR #1095) and #1093 (PR #1098), nothing wrong; the first seven: #900 (PR #916), #947 (PR #952), #988 (PR #991), #909 (PR #994) and #1012 (PR #1022), all with nothing wrong, and #1076 (parked on a step by Ben's hand that the brief did not name; Green after it), and #1090 (PR #1091), nothing wrong. #953 and #961 went on Ben's go.
- 2026-12-28, 13:07 UTC: count of worktrees: merged and still there 0; no commit of its own 0; unknown 0; open PR 1; locked 2 (the two builders); no readable HEAD 0; refused for another reason 4 (state branches); outside the folder 0. Count of loose branches: 0 in every class.

### Decided since the last merged state PR

- 2026-12-28: Ben, "Merge #1101 (Recommended)" at `df4f961` (PR #1101 issuecomment-8159090813): merged (`bf30182`).
- 2026-12-27: Ben asked why a player with 14 games this season is due on `1st`, and confirmed that career games count ("Yes, it stands"); the lists stay as they are.
- 2026-12-27: Ben, "Merge #1091 (Recommended)" at `3e5969b`, after dff-planner's read: merged (`b280f11`).
- 2026-12-27: Ben, "Merge #1089 (Recommended)" at `10ff4e0`: merged (`38ecd3d`).
- 2026-12-27: Ben, "Merge #1062 (Recommended)" at `5df6a93` (PR #1062 issuecomment-8126096708): merged (`98b9833`); and "As soon as it is Green" for PR #1083 (#558 issuecomment-8126097253): merged (`1b10dd3`).
- 2026-12-27: Ben, "Merge #1067", at `7dcafe2`: merged (`3e40424`).
- 2026-12-27: Ben, "Merge #1064" (PR #1064 issuecomment-8123459159).
- 2026-12-27: Ben, "Merge #1036 now (Recommended)" (PR #1036 issuecomment-8122010547).
- 2026-12-27: Ben, "Show it the next day": #1040 is built (#1040 issuecomment-8120308642).
- 2026-12-27: Ben, "Merge #1037 (Recommended)" (PR #1037 issuecomment-8120272531): the playoff line of #429 does not hold #521.
- 2026-12-26: Ben, "Merge #1035 (Recommended)" (PR #1035 issuecomment-8099403525), and "On the player's row (Recommended)" for #789 (issuecomment-8099305248).
- 2026-12-26: Ben, "Merge #1016 (Recommended)" (#962 issuecomment-8098686983).
- 2026-12-25: Ben, "Remove all three (Recommended)" for the hand-kept rookie ranks (#590), now #953 and #954.
- A merge that keeps Ben's word needed it in the session's own transcript (PR #970 and PR #938, 2026-12-25). On 2026-12-27 PR #1067 went through after a clear, on the word given in the same chat before it.

## Reference

- A merge that adds a migration is not made while a Daily Run is going: `etl-daily.yml` and `migrate.yml` do not wait for each other (PR #1062 issuecomment-8126158106).
- A planned drop of more than 20% of a table's rows is held by the shrink Gate, and the hold puts the rows back in the database (#953).
- The order of every lane: #884 issuecomment-8046088876. Lane rules: `GOAL-RUN.md`, "Lanes". Before a merge or a save: `GOAL-RUN-MERGE.md` (split off by PR #1000).
- Memory: the dispatch script holds the floor itself, 7,168 MB at every count (its default; `.claude/dispatch.json` sets none). One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured on #633 (issuecomment-8039778634, issuecomment-8040382382): about 90,000 tokens before any read, and the limit at the first dispatch or before it, in the seventh to the thirteenth session. In the fifteenth it came with three reviews started and no dispatch made. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder.
- Drafts are written with their full scratchpad path, never after a `cd`: on 2026-12-28 a failed `cd` put four drafts and a `sed` on `*.md` in the main checkout's root (only line endings changed; restored). `dispatch.ps1 -Apply` is run without `2>&1`, which stops it at git's first line.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- The main checkout's `check_pii.py` reads a scratchpad file too (since #984); a missing file inside the repository counts as clean. Check a comment's text before it is posted, never in the same batch.
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves:** on 2026-12-25 and 2026-12-27 a session wrote, committed and pushed from the branch's own worktree with no refusal, hooks included. If the write guard refuses it (2026-12-26, after a clear), use a small sparse clone of `state/dff-etl-manager` (`.claude/memory` and `scripts`) and run its `scripts/check_pii.py` on each file by hand, since the clone has no commit hook.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it. Piped straight to `Select-Object` it prints one empty row.
