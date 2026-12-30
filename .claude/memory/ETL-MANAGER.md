# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-30, 14:29 UTC, session `eb67e49e-110b-4626-b135-ad952d3654b0`, the lane's forty-seventh, started by Ben's own start line. **Prepared, at the size alarm of 300K;** three builders are listed (In flight), and no background run or subagent of this session is left. No compact since the clear. Current block: 108 lines, about 16,400 bytes. **Ben's `session-dispatch` word:** Ben typed the command in this chat again on 2026-12-30, after the clear; it carries over dff-planner's resets (`session-rules`, `references/reset.md`). `main` is at `68d02c5`, a merge of another lane whose `tests` run was not read; `839704f` (PR #1168), the last one of this lane, is green.

### Next (in order)

**First, PR #1171** (#1045, medium) at `4ca433a`: every check is green, and the review has one blocking finding, F1, upheld (PR #1171 issuecomment-8223948733): a stored id that no person decided can be overwritten with an empty one. dff-planner rules A or B there (label `waits:planner`). Then: send the builder the ruling's link (it changes nothing before that message), its one answer, a fresh re-check, the re-proof, and the merge on Green alone (no workflow names its files). It closes #1045.

**#1174** (low, no go needed) is dispatched (In flight): the hand-load button gets the name of Ben's private repository. Its merge is Ben's word. After it Ben can start the first `count-hand-load` (#1006).

**#551 brief 3** is dispatched (In flight), on the brief of #551 issuecomment-8223750687. After its merge and the first Daily Run with it: post the `[shadow]` counts on #551. Brief 4 waits for one saved day.

**#963** (medium; Ben's go is given) is next for a free builder place. Its card stands in Backlog; dff-planner is asked to read it once more and move it to Ready (on #963, label `waits:planner`).

**#1006:** the button is on `main` (PR #1161), but it can't work yet: Ben keeps the old name of his private repository, and the workflow asks for `dynasty-hand-load`, which does not exist (#1006 issuecomment-8223455799). The fix is #1174. Once it is on `main`: Ben's first `count-hand-load`; this manager reads its log once for any name and for "from the time of its last commit" with "2 file(s)" or more, posts the counts, and #1006 closes. The first `store-hand-load` waits for his decision on the shadow (#770).

**Then, in this order** (dff-planner: #884 issuecomment-8190439731). The Daily Run of 2026-12-30 had not started at 14:28 UTC; on a Wednesday it may come late. The password of `etl_writer` was changed that morning; by Ben's words GitHub has the new one since about 12:44 UTC, so the run should log in. **If it fails at the login, write that on #1006** (dff-planner takes it to Ben first); it is then no fault of a merge, and the reads below wait for the next green run.

1. **Read the scheduled Daily Run of 2026-12-30** and post on each ticket:
   - **#1125** (PR #1132): the `baseline` Chain passed; both tables hold 2011 to 2026; `dim_scoring_category` holds the line with both tackle columns; how long `01h` and `02i` took. Then the ticket closes. If a new category or a held `baseline` turns the data PR red: #1135. A fault in `02i` gets its fix first.
   - **#522** (PR #1153, `ab353ee`): the lines of `04q_period_points`, the half at Fantrax's reply position included; the seconds it took; whether the cut at 200 characters took codes from the replies line (#522 issuecomment-8191136280). Then dff-planner is asked whether the ticket closes.
   - **PR #1100** (#558): it is probably the first run with the season hold. Expected: no hold, and no `season not checked` line. Post what was read on #558.
   - **#965** (closed): no contract-moves line in the log; the step name `02k_contract_moves` stays (#965 issuecomment-8189217908).
   - **#592** (closed; PR #1152, `a5faf16`): `02k` ran on the published deadlines for the first time and the lists hold what they should.
2. **#1135** (low, no go needed up to 2027-01-18), once #1125 is closed: one test file, no turn. **#1173** (low) after #1125 too: the Chain `baseline` follows the date in an early renewal (dff-planner, 2026-12-30).
3. **#394's PR 2 is merged** (PR #1159, `71626f5`). Left: the first Daily Run that starts after 12:50 UTC on 2026-12-30: `04u_future_picks` ran with its four counts, the Chain `future_picks` passed, and `fact_draft_pick_future` was published or nothing changed. Then #394 closes (#394 issuecomment-8221430503).

No dynasty decision was applied up to the Daily Run of 2026-12-29, so the count for #1040 still waits.

**From #592:** `dim_choice_window` holds one row, `fa_keep` of 2026-2027, and none for `resign`. A kind with no row lists nothing, so both deadlines of 2027-28 are needed before November 2027 (#749 holds the dates).


A builder's idle session holds its worktree's lock: `claude stop <short id>`, the closeout with `--apply`, then `claude rm <short id>`.

**#953:** the way through is on `main` (#1090, PR #1091, `b280f11`). Left are Ben's two starts, in one sitting, after a Daily Run has ended: `owner-steps` with `delete-removed-sources`, then at once `etl-daily` with `accept_shrink` set to `fact_rookie_rankings` (#953 issuecomment-8127306095); they are in the queue since 2026-12-28. Then read the published table: none of the three sources, every other source with the rows it had. #953 closes on that, and #954 starts.

**#1079** (issuecomment-8158974170): left is the count of `03b`'s repair of the draft year (3 expected) after the next Close Day; then the ticket closes.

**After the first daily run that applied a dynasty decision:** post the count of corrected ranking rows on #1040. On or after 2027-01-10 the manager posts the start times on #1060.

**The turns:** `e551-roster-capture` (#551 brief 3) has `scripts/run_pipeline.py`, `docs/data_model.yml` and migrations. #1111 (medium; Ben's go: #1111 issuecomment-8165348121) comes after #1109 and #1147's PR 1; on `main` by 2027-04-01 (#884 issuecomment-8165179531); Ben's word merges it.

**Ben's hand steps:** the two starts of #953 (above), and later the first `count-hand-load` (#1006). The PC gets no database login any more. No session starts a workflow, sees a password or runs the count. A finished entry leaves the queue through dff-docs-manager.

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **#953:** see above. **#954** (low, the same go) starts then, and also takes the two options of #953 out of the workflow; Ben's word merges it.
   - **#394**: PR 1 is merged (PR #1018). Ben's first start is made and its table is right (#394 issuecomment-8099249960). PR 2 is merged too (PR #1159); its first run is read, above. #954 changes the same workflow file; it waits for #953 only.
3. **F4 of #879** (should a hand load survive a held Chain) goes to Ben with his decision on leaving the shadow; #968 is done (PR #1002). The next PR that changes `scripts/load_fantrax_history.py` makes `newest_at` of `build_unit` a required argument (PR #1002 issuecomment-8094581413).
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** #551 brief 3 (above), then #1109 (low; on `main` by 2027-01-31), then #1147's PR 1 (medium, new; by 2027-02-28; no brief and no go yet, with a migration), then #1111 (above), then #1041 (low; it changes `02j`) and after it #1130 (low; the 2012 half of `02j`, a PR of its own, with a turn on `docs/data_model.yml`), then #981 (medium; Ben's go; before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307). #996 (medium) goes behind the dated tickets here (#884 issuecomment-8093189240).
5. **#1045** (medium) is dispatched (In flight). Then **#484** with #997 riding on it (low), once #1045 is merged; it needs no turn on `scripts/run_pipeline.py` any more (#484 issuecomment-8223121037), and #997 carries `held` until it goes with #484. **#790** (medium) has no go; dff-planner asks Ben.
6. **#963**, by 2027-02-28; PR #1100, which it waited for, is merged. **#1128** (low) after both, on `main` by 2027-03-01.
7. **#551** (high): **Ben's go is given.** Brief 2 is merged (PR #1070, `4563c66`). Brief 5 has its new text (#551 issuecomment-8124696566); briefs 3 and 4 have added lines (issuecomment-8124511534, and for brief 4 issuecomment-8124975929); brief 7 is merged (above). Brief 3 is in flight; briefs 4 and 5 at their turn (brief 4 takes a turn for its migration, after brief 3 and one saved day). The final briefs and his answers: issuecomment-8097036284, which replaces the scoping's. Brief 1 is merged too (PR #1073). Read the briefs there for the turns on migrations and `scripts/run_pipeline.py`.
8. **#391** (medium; no go yet) after the chain of item 4, then #392, #393, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** the two starts of #953, dff-planner's entry. GitHub starts the daily run 2 to 22 hours late (#1060), so no check that waits for a Daily Run counts on an hour.
- **On dff-planner:** the card of #963; its ruling on F1 of PR #1171; brief 1 of #1147, with Ben's go, when #1109 is on its way.
- **Behind other tickets:** #523 waits on #1125, which fills the tables, and on #522. #111 is held until #523 is merged. The later briefs of #473 follow #1056. #403 waits for July 2027.

### In flight

- `e551-roster-capture` (#551 brief 3, medium): session `f36c2ca5-f45d-469c-baee-2b408190c6f9`, started 2026-12-30, 14:20 UTC, from `839704f`. At its PR: `pr-code-reviewer` with the supabase-auditor's file; two passes at 600 lines or more. Ben's word merges it: a migration, and workflows name the script. Not merged while a Daily Run is going. Two builders at work at most: `e1045-decided-match` is idle until its ruling.
- `e1045-decided-match` (#1045, medium): session `9d0c0cce-fd55-4517-8f29-25f985522676`, started 2026-12-30, 14:02 UTC, from `2d22f53` (#1045 issuecomment-8223346726). At its PR: the review at `high`, with the supabase-auditor's file only if a path is on its list; it closes #1045. Its PR #1171 is open at `4ca433a`.
- `e1174-hand-load-repo` (#1174, low): session `5bd2cd4f-c151-4cfa-bbad-8e339af6235d`, started 2026-12-30, from `839704f`. At its PR: the review at `low`, dff-planner's read (a workflow file), then Ben's word.
- Open PR of this lane: #1171.

### Peers

The general lane ends (#884 issuecomment-8095561403): this lane also gets `.github/workflows/` except `app-browser.yml`, the package lists, `run.ps1` and the setup files, and #452 and #681, both owner-led and not dispatched. dff-builder-manager is now dff-docs-manager, with the same app id; it writes the queue and pulls the main checkout. The texts are on `main` (PR #1009 and PR #1007), and the role file is now `.claude/agents/dff-lane-manager.md`.

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-docs-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: read which tickets the PR will close, `gh pr view <n> --json closingIssuesReferences`. PR #1008's text closed #953 by accident; it is open again (2026-12-26).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule). After it, one line goes to dff-docs-manager alone, for its pull (`GOAL-RUN.md`, "Lanes").
- At a dispatch the card moves to In Progress on board 2: `python <central checkout>/tools/board.py status @me 2 <issue URL> --to "In Progress"`.
- For the planner's count on #746 by 2027-01-18: #1165 (PR #1168), dispatched with no go on 2026-12-30, the fifteenth, nothing wrong; #1174, dispatched with no go on 2026-12-30, is the sixteenth, still open; #592 (PR #1152) is the newest, the fourteenth, nothing wrong; #965 (PR #1146), the thirteenth, nothing wrong; this lane made 11 no-go dispatches before 2026-12-29, the newest #683 (PR #1117) with #978 (PR #1122), nothing wrong; #1120 (PR #1124), nothing wrong, the twelfth; #1099 (PR #1104), nothing wrong; #1087 (PR #1095) and #1093 (PR #1098), nothing wrong; the first seven: #900 (PR #916), #947 (PR #952), #988 (PR #991), #909 (PR #994) and #1012 (PR #1022), all with nothing wrong, and #1076 (parked on a step by Ben's hand that the brief did not name; Green after it), and #1090 (PR #1091), nothing wrong. #953 and #961 went on Ben's go.
- 2026-12-30, 14:28 UTC: count of worktrees: merged and still there 1 (not this lane's); no commit of its own 0; unknown 0; open PR 2; locked 4; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: 0 in every class. count of remote branches: PR closed without a merge 3; left alone 9; 0 in every other class.

### Decided since the last merged state PR

- 2026-12-30: Ben, "Merge #1168 (Recommended)" at `b08ce96`, once `main`'s tests are green (PR #1168 issuecomment-8223558688): merged (`839704f`).
- 2026-12-30: Ben, "Merge #1100 (Recommended)" at `e3e0b4b` (PR #1100 issuecomment-8223507956): merged (`1354c6a`).
- 2026-12-30: Ben, "Build it now (Recommended)" for #1045 (#1045 issuecomment-8223250418).
- 2026-12-30: Ben, "Once it is Green again (Recommended)" for PR #1100's date and "Right after PR #1100 (Recommended)" for #551 brief 3 (#558 issuecomment-8222898456, #551 issuecomment-8222898464).
- 2026-12-30: Ben, "Merge #1161 (Recommended)" at `9050631` (PR #1161 issuecomment-8222441937): merged (`7aa6a20`).
- 2026-12-30: Ben, "Merge #1159 (Recommended)" at `d2df68c` (PR #1159 issuecomment-8221400574): merged (`71626f5`).
- 2026-12-29: Ben, "Merge both", PR #1152 at `f6f6b9e` and PR #1153 at `b3176fd` (PR #1152 issuecomment-8190713606): merged (`a5faf16`, `ab353ee`).
- 2026-12-29: Ben, "Merge #1146 (Recommended)" at `f0c98ab` (PR #1146 issuecomment-8189168984): merged (`7ca234e`).
- 2026-12-29: Ben, "Merge #1132 (Recommended)" at `34c58de`, once that day's Daily Run has finished (PR #1132 issuecomment-8186366755): merged (`55021d0`).
- 2026-12-28: Ben, "(a) Merge both", PR #1129 at `6d2a822` and PR #1121 at `dc23690` (PR #1129 issuecomment-8166356527): merged (`28019c6`, `47c87ae`).
- 2026-12-28: dff-planner's ruling, snaps count from 2013 on and 2012 from the stats rows; no number changes (#1056 issuecomment-8165987671).
- 2026-12-28: Ben, "Merge #1124 (Recommended)" at `db263ec` (PR #1124 issuecomment-8165053403): merged (`11e2db6`).
- 2026-12-28: Ben, "Merge #1122 (Recommended)" at `0be9db1` (PR #1122 issuecomment-8163535344): merged (`f9d7de3`).
- 2026-12-28: Ben, "Merge #1117 (Recommended)" at `a1d607c` (PR #1117 issuecomment-8162156026): merged (`2e86d4d`).
- 2026-12-28: Ben, "Merge #1110 (Recommended)" at `6249a01` (PR #1110 issuecomment-8161439771): merged (`a44c5f5`). What it left is #1115 (medium, held for Ben's answers on #864).
- 2026-12-28: Ben, "Merge #1104 (Recommended)" at `19f010e` (PR #1104 issuecomment-8159873026): merged (`b1ccbf8`).
- 2026-12-28: Ben, "Merge #1101 (Recommended)" at `df4f961` (PR #1101 issuecomment-8159090813): merged (`bf30182`).
- 2026-12-27: Ben asked why a player with 14 games this season is due on `1st`, and confirmed that career games count ("Yes, it stands"); the lists stay as they are.
- 2026-12-27: Ben, "Show it the next day": #1040 is built (#1040 issuecomment-8120308642).
- 2026-12-25: Ben, "Remove all three (Recommended)" for the hand-kept rookie ranks (#590), now #953 and #954.
- A merge that keeps Ben's word needed it in the session's own transcript (PR #970 and PR #938, 2026-12-25). On 2026-12-27 PR #1067 went through after a clear, on the word given in the same chat before it.

## Reference

- `tests/test_public_texts.py` runs in the `checks` job and goes red on a PR that makes a fact in `README.md` or `CONTRIBUTING.md` untrue (PR #1048).
- A merge that adds a migration is not made while a Daily Run is going: `etl-daily.yml` and `migrate.yml` do not wait for each other (PR #1062 issuecomment-8126158106).
- A planned drop of more than 20% of a table's rows is held by the shrink Gate, and the hold puts the rows back in the database (#953).
- The order of every lane: #884 issuecomment-8046088876. Lane rules: `GOAL-RUN.md`, "Lanes". Before a merge or a save: `GOAL-RUN-MERGE.md` (split off by PR #1000).
- Memory: the dispatch script holds the floor itself, 7,168 MB at every count (its default; `.claude/dispatch.json` sets none). One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured on #633 (issuecomment-8039778634, issuecomment-8040382382): about 90,000 tokens before any read, and the limit at the first dispatch or before it, in the seventh to the thirteenth session. In the fifteenth it came with three reviews started and no dispatch made. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder.
- At a re-proof the manager runs committed scripts only (`session-dispatch`, "Merging a builder's PR"). For counts, `supabase-dynasty`'s `execute_sql` with a `SELECT` does it.
- Drafts are written with their full scratchpad path, never after a `cd`: on 2026-12-28 a failed `cd` put four drafts and a `sed` on `*.md` in the main checkout's root (only line endings changed; restored). `dispatch.ps1 -Apply` is run without `2>&1`, which stops it at git's first line.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- The main checkout's `check_pii.py` reads a scratchpad file too (since #984); a missing file inside the repository counts as clean. Check a comment's text before it is posted, never in the same batch.
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves:** on 2026-12-25 and 2026-12-27 a session wrote, committed and pushed from the branch's own worktree with no refusal, hooks included. If the write guard refuses it (2026-12-26, after a clear), use a small sparse clone of `state/dff-etl-manager` (`.claude/memory` and `scripts`) and run its `scripts/check_pii.py` on each file by hand, since the clone has no commit hook.
- `.claude/dispatch.json` has no `builderToken`, so a builder pushes a workflow file itself; two builders in a row asked or were told (PR #1159, PR #1161). The git guard also refuses a read whose command text holds the words of a push: use Grep and Read for that.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it. Piped straight to `Select-Object` it prints one empty row.
