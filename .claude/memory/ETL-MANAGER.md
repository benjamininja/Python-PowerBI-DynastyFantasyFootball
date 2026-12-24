# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-24, 17:50 UTC, session `06b81b57-9ae9-4b1d-b829-84d446c58da6`, the lane's ninth. **Prepared for its reset by dff-planner; no new work is taken.** It started #558 brief 2 on Ben's word, had PR #928 read a second time and sent F11 and F12 to its builder; it passed 250,000 tokens at the save. **Ben's `session-dispatch` word stands:** Ben typed the command in this chat on 2026-12-24 at about 17:08 UTC, after a start line typed here by hand. It carries over a reset by dff-planner (`session-rules`, `references/reset.md`) and no other: after a start line pasted here by hand, end that turn at once, so that Ben's command can run. Before acting, read that file and the whole of `session-dispatch`'s `SKILL.md` as a file. No compact since its start. No background command or agent runs. The chat's folder is the main checkout. Current block: 58 lines, 8,903 bytes. Read list: about 47,000 bytes plus this block; #164 and #166 (about 41,000) were left out: nothing there changes a step below.

### Next (in order)

1. **#879, PR #928: the answer to F11 and F12.** `e879-hand-load` was told at 17:44 UTC (the list, the rulings and what closes each: PR #928 issuecomment-8041430209). F1 to F3 are closed, and both full passes are done. Look on the PR for its answer first. Then, in order: (a) a fresh reviewer re-checks F11 and F12 only, its packet naming the supabase-auditor's file too if `notebooks/etl_storage_pg.py` changed; (b) the ruling table, CI read once at the new head; (c) dff-planner's read is on the PR (the second item of its next start); (d) Ben's merge word by button (the PR changes `scripts/run_pipeline.py`), saying how F10 was solved and that F1 makes Ben save a fresh roster reply (`04r`) on the PC before each load, with the close-out of its builder; (e) one ticket, `Tier: unset`: F4 (should a load survive a hold: a product choice for dff-planner), the rest of F5 and F12, F14, F15 if it is not in, F17, and dff-app-manager's point (PR #928 issuecomment-8039326619) if F11's fix does not cover it. None of this lets the load leave shadow: that is parked with Ben.
2. **#926: read the daily run 51636709453,** started 2026-12-24 at 17:42 UTC, the first after PR #929's merge (`8cfd1a9`). Post on #926 how many roster spots changed, as a count, and whether `fact_fantasy_teams` and `fact_team_cap` were published with that day's `roster_captured_at`. Expected and ruled right: 28 values of Fantrax's own Salary Remaining go blank (#926 issuecomment-8037793896).
3. **#413, Close Day 2026-12-25:** post on #413 whether the ranks published, with the counts per board, format and position group of that first live run (asked by dff-planner too).
4. **PR #938 (#558 brief 2) at `c95d939`: review and re-proof.** Not urgent: it merges from 2027-01-08, on Green alone. One pass (medium, 420 lines) by the `cap-ledger-auditor` agent, since it changes only `02d` and a test. dff-planner's read is asked on the PR: the builder names one deviation from the brief. Its builder ended at its save at 215K; an answer round needs a fresh one on the same branch.
5. **The free slot, once PR #938's review is out: #857** (medium; Ben's go: issuecomment-8036681896, in his order after #558 brief 2). Ask Ben by button to start it now. It removes a workflow file, so the planner reads the PR and Ben's word merges it. **#558 brief 3** (low) after #879.
6. **#590: the findings are checked** (#590 issuecomment-8040380496). dff-planner says whether the host `fantasycalc.com` is added, and brings question 1 to Ben; questions 2, 3 and 5 are Ben's, and so is any removal of rows. Nothing to do here until the planner answers.
7. **`scripts/run_pipeline.py`, one builder at a time, after #879:** #909 (low, before #484; it may go under the low-tier trial), then #789 (medium; Ben's go: #789 issuecomment-8035215140; PR #901 of the app lane merges only together with it), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
8. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** nothing now; after a start line typed by hand, the `session-dispatch` command. Coming: the merge word for PR #928, the go to start #857, and #590's questions 2, 3 and 5.
- **On the planner:** the reset of this session; its read of PR #928 (issuecomment-8038436873) and of PR #938; the host question on #590.
- **Behind other tickets:** #906 (low, held until #392 has split `01a`), #790 (after #789), #484 (after #909's F6 and #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e879-hand-load`, session `d7f7ac36-acd9-48cf-9bbc-cb745391a88f`, #879, PR #928, last head read `8768425`: dispatched by the lane's seventh session on 2026-12-24 at 16:33 UTC, medium, no profile, not heavy. It works on F11 and F12.
- `e558-leg-season`, session `8c4dc445-0542-46b8-afa7-a3543622c7d5`, #558 brief 2, PR #938 at `c95d939`: dispatched by this session on 2026-12-24 at about 17:25 UTC on Ben's word (#558 issuecomment-8040816381), medium, no profile, `venv: light`, not heavy. Ended at its save, idle.
- `e826-migration-order`, session `429661fe-6ced-4d33-af56-dc498dda2096`: done, worktree and branch gone; `claude rm` was not run, since the script printed no `removed`.

### Peers

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-builder-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- For the planner's count on #746 by 2027-01-18: this lane made 1 no-go dispatch, #900 on 2026-12-24, merged, nothing went wrong.
- count of worktrees, 2026-12-24: merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 5; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: merged 2 (the general manager's sweep); open PR 0; tip differs from its merged PR's head 0; PR closed without a merge 0; no PR 0; could not be checked 0.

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
- 2026-12-24: Ben's ruling, by button: the hand load reads the time in a download's name as Central (PR #928 issuecomment-8038479575).
- 2026-12-24: the manager's call: dff-app-manager's point on `02e` stays out of PR #928 and goes on the follow-up ticket (#879 issuecomment-8039600571).
- 2026-12-24: Ben's word, by button in this session, to start #558 brief 2 now (#558 issuecomment-8040816381).
- 2026-12-24: the manager's ruling on F12 of PR #928 replaces the one on F5 (later work): the check goes into the write's transaction (PR #928 issuecomment-8041430209).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor starts at 4,096 MB, so the manager checks the 7 GB by hand. One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured twice on #633 (the seventh session: issuecomment-8039778634; the eighth: issuecomment-8040382382): about 90,000 tokens before any read, 138,000 to 163,000 after the start-up reads, the limit at the first dispatch or before it. A third time in the ninth session (#633, 2026-12-24): the limit at the first dispatch again. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Who sent a start line is read from the message alone: inside a `cross-session-message` tag it is a session's, with no tag it is Ben's (tools #417 issuecomment-8039383263).
- **The hand-over to Ben, until the tools PR for tools #417 merges** (Ben's choice by button, 2026-12-24: tools #417 issuecomment-8039383263): beside the one line to dff-planner, Ben gets each of these in a code block of its own: `/clear`; the role's start line with the stop text of that comment; the `session-dispatch` command.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder. The state worktree needs its own light `.venv` for the commit hook; it has one.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- `check_pii.py` refuses a file outside its repository. Check a comment's text before it is posted, never in the same batch: the seventh session posted one beside its own check (checked after, clean).
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves go from a small clone of `state/dff-etl-manager` in the session's scratchpad.** After a clear the write guard counts the folder of that branch's worktree as another session's and refuses a write there. The clone has no commit hook, so run its `scripts/check_pii.py` on each file by hand. Comment files are written there too, in `builder-state/`. The old worktree is level with `b2a7994` and is not needed.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
