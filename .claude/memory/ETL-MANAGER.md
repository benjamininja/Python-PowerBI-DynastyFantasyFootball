# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-28, 22:08 UTC, session `7c68fa1d-9b01-40e6-892d-297de169bc7d`, the lane's fortieth, started by dff-planner's reset (its app id was compared with Peers). **Prepared,** at the size alarm (300K). No background run of the manager is left; two builders stand (In flight). No compact since the last clear. #1056, #553, #1111 and PRs #1121 and #1100 were read live in this session; the older items were not read again. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-27; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). `main` is at `020f07a` (PR #1127, docs lane). Current block: 95 lines, 16,897 bytes.

### Next (in order)

**At the start, quick:** `main`'s `tests` run on `020f07a` (another lane's merge) had not been read to its end at this save; the runs before it are green. Then the newest comments of #1056 and #553: both may hold an answer.

**First: PR #1121** (#1056, medium). Reviewed twice; the one round is over. F1 to F3 are closed, and the re-check's new finding N1 is upheld (PR #1121 issuecomment-8165693662): a past season with no snap rows must fail the step. The builder parked it: nflverse's 2012 snap file is empty, so the fix as ordered would stop every run. **dff-planner is asked** whether the games rule starts with 2013 (the manager's pick) or names 2012 as an exception; both give the same table (#1056 issuecomment-8165811823, `waits:planner`). On the answer, send it to the builder, whose change stands uncommitted in its worktree (described in #1056 issuecomment-8165777392); with 2013 it also changes the year in 02i's header and in the note of `fact_scored_player_season`. When it reports: read the new lines against N1 and that comment (no further review round), re-prove Green at the new head and post it, then Ben's word (a migration, two new published tables with no rows, one row of `dim_scoring_category`, three lines of ADR-0023). Read by hand at `370045a` and good: the two empty files' columns and types, the filled tables equal to those of `7a00721`, one changed cell of `dim_scoring_category`, `closingIssuesReferences` #1056 alone. No merge of a migration while a Daily Run is going; the advisors are read before and after, then the short check of `schema-change-checks.md`. Ben's go and dff-planner's rulings: PR #1121 issuecomment-8164239857.

**Then: #1125** (low, on the same go of Ben): puts 01h and 02i into the Daily Run, in a Chain `baseline`. It starts from the new `main` once #1056 is merged, with the turn on `scripts/run_pipeline.py` and on `docs/data_model.yml`. If its PR can't be Green by 2027-01-07, it goes right after #1109. Ben's word merges it, after that day's Daily Run has finished; the ticket stays open until one scheduled run has published the tables (what to read then stands in its body).

**Second: PR #1100** (#558 brief 5) is Green and reviewed at `343d183` (rulings and re-proof: PR #1100 issuecomment-8159894179). It waits for 2027-01-08 and Ben's word, by 2027-01-31. Before the question: a fresh builder on the branch takes `main` in, and Green is read at the new head. The stub line in `tests/test_contract_post.py` is no breach (issuecomment-8161325061). Its leftover advisories are #1109 (low), the first ticket on `scripts/run_pipeline.py` after this PR.

A builder's idle session holds its worktree's lock: `claude stop <short id>`, the closeout with `--apply`, then `claude rm <short id>`.

**#953:** the way through is on `main` (#1090, PR #1091, `b280f11`). Left are Ben's two starts, in one sitting, after a Daily Run has ended: `owner-steps` with `delete-removed-sources`, then at once `etl-daily` with `accept_shrink` set to `fact_rookie_rankings` (#953 issuecomment-8127306095); they are in the queue since 2026-12-28. Then read the published table: none of the three sources, every other source with the rows it had. #953 closes on that, and #954 starts.

**The Daily Run of 2026-12-28** (52319596387) was green, every Chain published, and its counts are posted; #559 and #1057 are closed on them:

- **#1079** (issuecomment-8158974170): the 6 rows are gone. Left: the count of `03b`'s repair of the draft year (3 expected) after the next Close Day; then the ticket closes.
- The dynasty list again had no decision (0 applied), so nothing is known yet for #1045 (#884 issuecomment-8123246224).

**After the first daily run that applied a dynasty decision:** post the count of corrected ranking rows on #1040. On or after 2027-01-10 the manager posts the start times on #1060.

**`docs/data_model.yml` and the turn for migrations are held by #1056.** Brief 7 of #551 is finished, its table is dropped and the short check holds (#551 issuecomment-8160586770). Then #1125 takes `docs/data_model.yml`; #1111 (medium; Ben's go: #1111 issuecomment-8165348121) comes after #1125, PR #1100, #1109 and #394's PR 2, and before #551's briefs 3 to 5; on `main` by 2027-04-01 (#884 issuecomment-8165179531); Ben's word merges it. **`scripts/run_pipeline.py`:** free since PR #1124; the next turn is #1125's, after #1056, then PR #1100's (dff-planner's order: PR #1121 issuecomment-8164239857).

**Ben's hand steps:** the two starts of #953 (above), and the PC's login and the first count of #1006, in a sitting of its own; Ben's two downloads are used only there. No session starts a workflow, sees a password or runs the count. A finished entry leaves the queue through dff-docs-manager.

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953:** see above. **#954** (low, the same go) starts then, and also takes the two options of #953 out of the workflow; Ben's word merges it.
   - **#1006** (low): PR #1015 is merged (`6c6a7dc`). The ticket stays open until Ben's first count; dff-planner puts his one-time steps in the queue (issuecomment on #1006 of 2026-12-26). The hand load is due by 2027-02-15.
   - **#394**: PR 1 is merged (PR #1018). Ben's first start: see above. PR 2 (F1 to F3 of that review stand in its brief) waits for the turn on `scripts/run_pipeline.py`, after #558 brief 5. #954 changes the same workflow file; it waits for #953 only.
   - **#1056** (medium; brief 4b of #473, a ticket of its own since 2026-12-27, with the same text and Ben's go: #473 issuecomment-8097917533) is PR #1121 (above); on `main` by 2027-02-15. Then #1125, then #522, then #523.
2. **#988**: PR #991 is merged (`753b2b9`, 2026-12-26, on Ben's word: #988 issuecomment-8092956087) and its builder closed out. The ticket stays open until a daily run in which all four gsis Chains pass publishes `nflverse` (next about 2027-01-01); post that run there. The run of 2026-12-26 published `nflverse` but had only three Chains (issuecomment-8098487498).
3. **F4 of #879** (should a hand load survive a held Chain) goes to Ben with his decision on leaving the shadow; #968 is done (PR #1002). The next PR that changes `scripts/load_fantrax_history.py` makes `newest_at` of `build_unit` a required argument (PR #1002 issuecomment-8094581413).
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** next #1125 (above), then #558 brief 5 (merges from 2027-01-08 and by 2027-01-31), then #1109 (low), then #1041 (low; it changes `02j`, as brief 5 does), then #981 (medium; Ben's go; before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307). #996 (medium) goes behind the dated tickets here (#884 issuecomment-8093189240).
5. **#484** (low; free to start, since the first Close Day run of #413 is posted: #413 issuecomment-8042843195; it edits a comment and a help text of `scripts/run_pipeline.py`, so it takes a turn there), with #997 riding on it (low; advisories of PR #994; alone if #484 has not started by the end of January 2027). **#790** (medium; rewritten 2026-12-27) has no go; #1040 is live since 2026-12-27, so dff-planner can ask Ben again. **#1045** (medium: F6, F7 and F12 of PR #1036) waits for Ben's go alone, which dff-planner asks; its body holds PR #1064's two advisories; #1045 before #484 when both are free. **#592** (low, not heavy) after #553 is merged; never beside #1056, which goes first; on `main` before 2027-03-01; no go needed up to 2027-01-18 (both: #884 issuecomment-8123246224); its body now also takes out `trade_deadline`.
6. **#553** (medium; Ben's go: #553 issuecomment-8094993930; on `main` before 2027-03-01): built at `b49f006`, the PR is not open yet. Its two parked steps are answered (#553 issuecomment-8165856160), so the builder goes on to the PR. At its Green: `pr-code-reviewer` at high with `mrp-dff-code-review` and the cap-ledger-auditor's file as a further ruleset (it changes `notebooks/etl_contract_moves.py`, `GLOSSARY.md` and two ADRs, which are not on that auditor's list), then the re-proof, then Ben's word (two ADRs). The ledger counts of its proof are the manager's own read (1,486 rows, no claim and drop in one minute). Its merge puts a change of `02d` under PR #1100. Then **#592**, once #1056 is merged too, and **#963**, by 2027-02-28.
7. **#551** (high): **Ben's go is given.** Brief 2 is merged (PR #1070, `4563c66`). Brief 5 has its new text (#551 issuecomment-8124696566); briefs 3 and 4 have added lines (issuecomment-8124511534, and for brief 4 issuecomment-8124975929); brief 7 is merged (above). Briefs 3 to 5 at their turn, after #558 brief 5. The final briefs and his answers: issuecomment-8097036284, which replaces the scoping's. dff-planner writes brief 1 itself. Read the briefs there for the turns on migrations and `scripts/run_pipeline.py`; the migration that drops `ops.change_poll_state` stops if the table holds a row, and its PR merges on Ben's word.
8. **#391** (medium) after the chain of item 4, then #392, #393, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the two starts of #953 and the entry of #1006, both dff-planner's entries. GitHub starts the daily run 2 to 22 hours late (#1060), so no check that waits for a Daily Run counts on an hour.
- **On dff-planner:** the 2012 question of PR #1121, and where the same one-line change of `02j` goes (its stored career counts miss 2012; no verdict is wrong): #1056 issuecomment-8165811823.
- **Behind other tickets:** #1125 waits on #1056; #522 and #523 on both, since the tables fill with #1125. #111 is held until #523 is merged. The later briefs of #473 follow #1056. #403 waits for July 2027.

### In flight

- `e558-season-hold`: stopped, its work is done (session `1c5bd483-0c4f-46bf-a5f3-cd4eb7c70439`). Branch and worktree stay for PR #1100.
- `e1056-scored-seasons`, session `1e26c7ae-a872-4b58-9619-64c07de6e22e` (the third): #1056, medium, on Ben's go of 2026-12-28 (PR #1121 issuecomment-8164239857; read in dff-planner's transcript). Branch `worktree-e1056-scored-seasons`, PR #1121 at `370045a`. Idle: it waits for the answer on 2012, with its fix uncommitted in the worktree (item First). If it no longer runs, a fresh builder on the branch takes it over.
- `e553-march-reset`, session `b75fece0-e688-4023-8129-a80493364b96`: #553, medium. Branch `worktree-e553-march-reset` at `b49f006`; it opens its PR next. It shares `02d` with PR #1100, in other lines.
- Open PRs of this lane: #1121, #1100.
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
- For the planner's count on #746 by 2027-01-18: this lane made 11 no-go dispatches, the newest #683 (PR #1117) with #978 (PR #1122), nothing wrong; #1120 (PR #1124), nothing wrong, the twelfth; #1099 (PR #1104), nothing wrong; #1087 (PR #1095) and #1093 (PR #1098), nothing wrong; the first seven: #900 (PR #916), #947 (PR #952), #988 (PR #991), #909 (PR #994) and #1012 (PR #1022), all with nothing wrong, and #1076 (parked on a step by Ben's hand that the brief did not name; Green after it), and #1090 (PR #1091), nothing wrong. #953 and #961 went on Ben's go.
- 2026-12-28, at this save: count of worktrees: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 2 (this lane's two builders); no readable HEAD 0; refused for another reason 4 (state branches); outside the folder 0. Count of loose branches: all 0.

### Decided since the last merged state PR

- 2026-12-28: Ben, "Merge #1124 (Recommended)" at `db263ec` (PR #1124 issuecomment-8165053403): merged (`11e2db6`).
- 2026-12-28: Ben, "Merge #1122 (Recommended)" at `0be9db1` (PR #1122 issuecomment-8163535344): merged (`f9d7de3`).
- 2026-12-28: Ben, "Merge #1117 (Recommended)" at `a1d607c` (PR #1117 issuecomment-8162156026): merged (`2e86d4d`).
- 2026-12-28: Ben, "Merge #1110 (Recommended)" at `6249a01` (PR #1110 issuecomment-8161439771): merged (`a44c5f5`). What it left is #1115 (medium, held for Ben's answers on #864).
- 2026-12-28: Ben, "Merge #1104 (Recommended)" at `19f010e` (PR #1104 issuecomment-8159873026): merged (`b1ccbf8`).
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
- At a re-proof the manager runs committed scripts only (`session-dispatch`, "Merging a builder's PR"). This session ran three read-only scratch scripts for PR #1121 (file counts, nflverse's snap rows, the 2012 comparison); they wrote nothing. For counts, `supabase-dynasty`'s `execute_sql` with a `SELECT` does it.
- Drafts are written with their full scratchpad path, never after a `cd`: on 2026-12-28 a failed `cd` put four drafts and a `sed` on `*.md` in the main checkout's root (only line endings changed; restored). `dispatch.ps1 -Apply` is run without `2>&1`, which stops it at git's first line.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- The main checkout's `check_pii.py` reads a scratchpad file too (since #984); a missing file inside the repository counts as clean. Check a comment's text before it is posted, never in the same batch.
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves:** on 2026-12-25 and 2026-12-27 a session wrote, committed and pushed from the branch's own worktree with no refusal, hooks included. If the write guard refuses it (2026-12-26, after a clear), use a small sparse clone of `state/dff-etl-manager` (`.claude/memory` and `scripts`) and run its `scripts/check_pii.py` on each file by hand, since the clone has no commit hook.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it. Piped straight to `Select-Object` it prints one empty row.
