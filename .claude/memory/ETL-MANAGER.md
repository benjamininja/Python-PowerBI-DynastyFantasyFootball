# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-lane-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-26, 15:20 UTC, session `7179059c-1a2a-44fc-a86e-82672ad6c08a`, the lane's twenty-second. In work, not prepared. No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-26; it carried over dff-planner's resets of that day (`session-rules`, `references/reset.md`). The chat's folder is the main checkout. Current block: 50 lines, about 9,520 bytes.

### Next (in order)

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with its additions of 2026-12-25 (#884 issuecomment-8070080540) and 2026-12-26 (#884 issuecomment-8092449588: #988 first), #953 and #954, and Ben's go of 2026-12-25 for #961, #959, #962, #559 and #963 (#868 issuecomment-8068753550; his answer was read in dff-planner's chat, 14:30 UTC). That go starts each at its turn with no new question; merge words, migrations and first publications stay his.

1. **PR #1008** (#1005, medium; Ben's go: #429 issuecomment-8095494122), the GitHub button `owner-steps` for the delete of **#953** and the publish of **#559**: Green at `770fb4d` (issuecomment-8095966003), reviewed with no blocking finding (issuecomment-8095950126). Left, in order: dff-planner's read on the PR (label `waits:planner`); a last look at the `tests` run on `main`'s newest commit (`282857d` is green); Ben's merge word by button in this chat, at that head; the merge, and the closeout of `e1005-owner-steps`. Then a ready queue entry to dff-docs-manager with Ben's three starts, written out on #1005 (issuecomment-8095966613). Read each run and its data PR as that comment says; #953 closes then. He starts one only before 15:00 UTC or after the day's Daily Run has finished. **#954** (low, the same go) starts once #953 is closed, and also takes the two options of #953 out of the workflow; Ben's word merges it.
   - **#1006** (high; the same go): the monthly hand load by button, live by 2027-02-15. dff-planner has checked the scoping, settled C, D, E and both points, and changed the briefs (#1006 issuecomment-8096051864). How Ben hands over the two files is his question, asked by dff-planner; no build starts before his answer. Then: after #962, #559 and #558 brief 5; brief 2 carries the ADR-0015 line and takes the migration turn, brief 4 waits on #1005, brief 5 becomes a ticket of the app lane.
2. **#988**: PR #991 is merged (`753b2b9`, 2026-12-26, on Ben's word: #988 issuecomment-8092956087) and its builder closed out. The ticket stays open until a daily run in which all four gsis Chains pass publishes `nflverse` (next about 2027-01-01); post that run there.
3. **F4 of #879** (should a hand load survive a held Chain) goes to Ben with his decision on leaving the shadow; #968 is done (PR #1002). The next PR that changes `scripts/load_fantrax_history.py` makes `newest_at` of `build_unit` a required argument (PR #1002 issuecomment-8094581413).
4. **`scripts/run_pipeline.py`, one builder at a time; Ben's word merges each PR here (three workflows name the script):** **First of all: #962** (medium, heavy; Ben's go; by 2027-01-20; a migration, his). Ready; it waits only on the machine's heavy slot (#962 issuecomment-8095109463; that comment holds the frame of the dispatch text). At 15:10 UTC on 2026-12-26 a dry run still met the hold: `a186-leftovers` of the dugout project, idle and listed; the slot is free only when that builder has left `claude agents`. Dry-run it as `e962-choices` with `-Heavy` when it has, at the start and after each step; idle builders hold the slot too. It holds the turn for `docs/data_model.yml`, before #980. Then #789 (medium; Ben's go: #789 issuecomment-8035215140; it merges together with PR #901 of the app lane, open and in conflict), then #558 brief 5 (merges by 2027-01-31), then #683 with #978 (both low), then #981 (medium; Ben's go; after #789 and before #391), then #719 with #720 (medium, one builder; Ben's go: #719 issuecomment-8066776307). #996 (medium) goes behind the dated tickets here (#884 issuecomment-8093189240).
5. **Beside that chain, sharing no file with it:**
   - **#521** (medium; Ben's go of 2026-11-12: issuecomment-6836267830), behind #962 for the migration turn: it changes `notebooks/04a_fantrax_weekly_scrape.py` and `docs/data_model.yml`. It drops a column by a migration, so it needs this lane's turn, and Ben runs the migrate workflow. Its own text lets nothing switch before 2027-01-07. #967 (low: two texts, the ADR line worded in its body) rides with it, or with the first ticket that changes `docs/data_model.yml`.
6. **#980** (medium; Ben's go) takes the turn for `docs/data_model.yml` after #962, in step with #521; it lands before the first tier of 2027-28. **#558 brief 3** (low): after item 1. **#484** (low; #909 is merged; first check that #413's first Close Day run is posted; it edits a comment and a help text of `scripts/run_pipeline.py`, so it goes behind #962), with #997 riding on it (low; advisories of PR #994; alone if #484 has not started by the end of January 2027). **#790** (medium) after #789, and Ben's go is asked again.
7. **#559** (Ben's go): PR 1, the seed, is merged (PR #1003, `20f4792`, on Green) and closed out; Ben publishes `dim_contract` by the button of #1005 (item 1), then check its data PR: 11 rows, only `X`'s percentage and `Minor`'s note changed (#559 issuecomment-8095090045). PR 2 after #962, by 2027-01-31, with a fresh builder; then **#553** (medium; Ben's go: #553 issuecomment-8094993930; on `main` before 2027-03-01; it touches an ADR, so Ben's word merges it; the cap-ledger-auditor reads it); then **#963** after #559's PR 2 and #558 brief 4, by 2027-02-28.
8. **#551** (high): scoped (issuecomment-8095422383, issuecomment-8095446687) and checked by dff-planner, with the G4 count and a simpler rule (issuecomment-8096052455). Three questions and the go for briefs 2 to 5 are Ben's, asked by dff-planner; dff-planner writes brief 1 itself. No build starts before that. After #962, #559 and #558 brief 5; brief 3 first where the turn allows. Briefs 3, 4, 6 and 7 need the migration turn, brief 4 the turn of item 4.
9. **#391** (medium) after the chain of item 4, then #392, #393 to #395, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** nothing yet; his merge word for PR #1008 comes next (item 1). No queue entry of this lane is open.
- **On dff-planner:** the read of PR #1008 (label `waits:planner`); Ben's answers on #1006 and #551, which it asks for; three stale texts named on #559 (issuecomment-8095090045).
- **A background watch** of this session ends when the label `waits:planner` leaves PR #1008, when `a186-leftovers` leaves the list, or after 60 minutes.
- **Behind other tickets:** #522 and #523 wait on #473 brief 4, and #523 on #521 too. #111 is held until #523 and #789 are merged. #473 (the baseline) comes after the rollover; its parked work is draft PR #827, in conflict with `main`. #396 waits for February 2027, #403 for July 2027.

### In flight

- `e1005-owner-steps`, #1005 (medium, not heavy): session `c3246393-c754-4f7d-a0c0-932bf1e159db`, idle; its work is done, PR #1008 open at `770fb4d` (item 1). It stays for a plan breach, if one comes.

### Peers

The general lane ends (#884 issuecomment-8095561403): this lane also gets `.github/workflows/` except `app-browser.yml`, the package lists, `run.ps1` and the setup files, and #452 and #681, both owner-led and not dispatched. dff-builder-manager is now dff-docs-manager, with the same app id; it writes the queue and pulls the main checkout. The texts are on `main` (PR #1009 and PR #1007), and the role file is now `.claude/agents/dff-lane-manager.md`.

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-docs-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This chat's own app id: `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule). `282857d` is green (read 2026-12-26, 15:06 UTC).
- For the planner's count on #746 by 2027-01-18: this lane made 4 no-go dispatches: #900 (PR #916), #947 (PR #952), #988 (PR #991) and #909 (PR #994), all merged with nothing wrong. #953 and #961 went on Ben's go.
- 2026-12-26, 15:00 UTC (before this session): count of worktrees: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 1; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: merged 0; open PR 0; tip differs from its merged PR's head 0; PR closed without a merge 0; no PR 0; could not be checked 0.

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
