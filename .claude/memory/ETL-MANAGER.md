# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-24, about 15:50 UTC, session `c9429d9a-9e3e-4114-b3ac-b7d009701a49`, the lane's fifth; no compact since its start. Ben invoked `session-dispatch` in it. Saved past 215K, so the app's compact is the next step; the boundary after it is a clear, and one is due anyway: `session-dispatch` and `dispatch.ps1` changed with tools PR #435 (a builder start needs 7,168 MB free). Current block: 54 lines, 6,661 bytes. Read list: about 47,000 bytes plus this block and the #164 and #166 resolutions (about 41,000).

### Next (in order)

1. **#879: PR #928**, head `56189e8` (`main` with #926 taken in, the comment in `scripts/run_pipeline.py` back), every check green, the branch check passed. Running: the code review (one pass, `pr-code-reviewer` with the cap-ledger-auditor's file as a further ruleset) and the planner's read of one point, the download stamp read as Eastern time. Then: post and rule the findings, one answer round if any is blocking, the re-proof, Ben's merge word by button. No `--write` of the hand load before it merges, and none after it without Ben: whether the load leaves shadow is parked.
2. **#926, after the merge:** PR #929 merged as `8cfd1a9`. Read the first daily run after it (the cron is 11:17 UTC, but the last two started near 17:55 UTC, so it may be today's) and post on #926 how many roster spots changed, as a count, and whether `fact_fantasy_teams` and `fact_team_cap` were published with that day's `roster_captured_at`. Expected and ruled right: 28 values of Fantrax's own Salary Remaining go blank (#926 issuecomment-8037793896).
3. **#413, Close Day 2026-12-25:** post on #413 whether the ranks published, with the counts per board, format and position group of that first live run (asked by dff-planner too).
4. **#590:** `e590-terms` is running (research, no PR). At its end: read its one comment on #590 against the brief, close it out, and take its open questions to Ben with dff-planner. Any removal of rows is Ben's.
5. **The next free slot: #558 brief 2** (medium; Ben's go: #558 issuecomment-7997771251; changes `02d`); dispatch text on the ticket (issuecomment-8035739452); merges from 2027-01-08. **Brief 3** (low) after #879. A dispatch needs Ben's go in the session that starts it.
6. **#857** (medium; Ben's go: issuecomment-8036681896) after #558 brief 2. It removes a workflow file, so the planner reads the PR and Ben's word merges it.
7. **`scripts/run_pipeline.py`, one builder at a time, after #879:** #909 (low, before #484; it may go under the low-tier trial), then #789 (medium; Ben's go: #789 issuecomment-8035215140; PR #901 of the app lane merges only together with it), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
8. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** nothing now. Coming: the merge word for PR #928, with the close-out of its builder.
- **On a free slot:** #558 brief 2, then #857. Both slots are taken.
- **On the planner:** its read of PR #928 on the time zone of the download stamp (asked 2026-12-24).
- **Behind other tickets:** #906 (low, held until #392 has split `01a`), #790 (after #789), #484 (after #909's F6 and #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e879-hand-load`, session `4f792aa6-9099-410f-b406-f91843f0f3f0`, #879, PR #928 at `56189e8`, waits for the review. Dispatched by the lane's fourth session, so its closeout needs Ben's direct word in this one.
- `e590-terms`, session `07a878cc-ceaa-4d25-ae8d-ab71713637c1`, #590, profile research, dispatched by this session on 2026-12-24 at `8cfd1a9`.
- `e826-migration-order`, session `429661fe-6ced-4d33-af56-dc498dda2096`: done, worktree and branch gone; `claude rm` was not run, since the script printed no `removed`.

### Peers

dff-planner, dff-builder-manager, dff-app-manager, tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- For the planner's count on #746 by 2027-01-18: this lane made 1 no-go dispatch, #900 on 2026-12-24, merged, nothing went wrong.
- count of worktrees, 2026-12-24: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 4; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: merged 0; open PR 0; tip differs from its merged PR's head 0; PR closed without a merge 0; no PR 0; could not be checked 0.

### Decided since the last merged state PR

- 2026-12-23: the five routing rules between the lanes are on `main` (PR #903): read them in `GOAL-RUN.md`, "Lanes".
- 2026-12-23: PR #899 (#558 brief 4) merged as `a0dc402` on Green, no blocking finding (PR #899 issuecomment-8005135014); its builder is closed out.
- 2026-12-23: Ben's go for #590 and #826, by button (items 4 and 5).
- 2026-12-23: rulings on #413: the step is `04h`, and DEF, TQB and TK get rows (issuecomment-8004823400).
- 2026-12-24: Ben's word, by button, to merge PR #904 at `73b9af9` and close out its builder (PR #904 issuecomment-8034052972).
- 2026-12-24: Ben's go for #789, after #879 (#789 issuecomment-8035215140), and his word to wake #413's builder for F1, by button.
- 2026-12-24: Ben's words by button: merge PR #902 at `447f583` and close out its builder (PR #902 issuecomment-8036164329; merged as `e5970ca`, closed out), merge PR #919 at `55d950e` when green (merged as `fc67f79`), and send tools-planner the context-hook proposal (tools #405 issuecomment-8036102781).
- 2026-12-24: Ben's go for #857 (issuecomment-8036681896), and his word that the manager runs once the search #879's builder was refused, both by button.
- 2026-12-24: Ben's go for #926, ahead of #590, by button (#926 issuecomment-8037085274).
- 2026-12-24: PR #916 (#900) merged as `8de70c2` on Green, no finding (PR #916 issuecomment-8035621222).
- 2026-12-24: Ben's words, by button: the manager runs #926's refused proof script once (PR #929 issuecomment-8037503987); merge PR #929 at `2231858` and close out its builder (issuecomment-8037625366; merged as `8cfd1a9`, closed out).
- 2026-12-24: Ben's go, by button in this session, to start #590 (#590 issuecomment-8038288807).
- 2026-12-24: dff-planner's ruling on F1 and F3 of PR #929: no new ticket (#926 issuecomment-8037793896).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor starts at 4,096 MB, so the manager checks the 7 GB by hand. One builder holds about 450 MB. Two builders at once at most.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder. The state worktree needs its own light `.venv` for the commit hook; it has one.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
