# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-24, 16:40 UTC, session `05f73e35-74c3-4e55-9601-13630848a7e8`, the lane's seventh. **Prepared for its reset by dff-planner; no new work is taken.** It started the fresh builder for #879 and did nothing else: it reached 215K at that dispatch (Reference, Start-up). **Ben's `session-dispatch` word stands:** Ben typed it in this chat, in this session, on 2026-12-24 at 16:27 UTC. It carries over a reset by dff-planner (`session-rules`, `references/reset.md`) and no other: after a start line typed here by hand, ask for it once. Before acting, read that file and the whole of `session-dispatch`'s `SKILL.md` as a file. No compact since its start. No background command runs. **Look at the session's folder first:** a `cd` moved this chat into the worktree of `e879-hand-load`. If it is still there after the clear, write nothing in it, and tell Ben before that builder's close-out, which needs the folder free. Current block: 57 lines, 8,597 bytes. Read list: about 47,000 bytes plus this block; the #164 and #166 resolutions (about 41,000) were not read in this session.

### Next (in order)

1. **#879: PR #928, in work.** The fresh builder `e879-hand-load` writes the tests for F1 to F3, corrects the PR body and answers the three findings once (its brief in short: #879 issuecomment-8039600571). At its green head: (a) a fresh reviewer re-checks F1 to F3 only (the findings: PR #928 issuecomment-8038731468); (b) the ruling table, CI read again; (c) the planner's read is on the PR, or is asked again (issuecomment-8038436873); (d) Ben's merge word by button, saying how F10 was solved and that F1 makes Ben save a fresh roster reply on the PC before each load, with the close-out of its builder; (e) one ticket, `Tier: unset`, for what is left of F4 (should a load survive a hold: a product choice for dff-planner), for F5, and for dff-app-manager's point on `02e` run on its own (PR #928 issuecomment-8039326619; no trigger on the PC today, which has no raw folder). None of this lets the load leave shadow: that is parked with Ben.
2. **#926, after the merge:** PR #929 merged as `8cfd1a9`. Read the first daily run after it (the cron is 11:17 UTC, but the last two started near 17:55 UTC, so it may be today's) and post on #926 how many roster spots changed, as a count, and whether `fact_fantasy_teams` and `fact_team_cap` were published with that day's `roster_captured_at`. Expected and ruled right: 28 values of Fantrax's own Salary Remaining go blank (#926 issuecomment-8037793896).
3. **#413, Close Day 2026-12-25:** post on #413 whether the ranks published, with the counts per board, format and position group of that first live run (asked by dff-planner too).
4. **#590:** `e590-terms` has posted its findings (#590 issuecomment-8038420201) and ended: RotoBaller likely rejected, FantasyCalc and mystery_iono unresolved, six open questions. Not yet done: read the comment against the brief; close the builder out (this chat dispatched it, In flight); then its park, for dff-planner and Ben: FantasyCalc's terms sit on the host without www, outside the brief's two hosts, so either that host is added or Ben reads the pages in his browser. Any removal of rows is Ben's.
5. **The free slot, once `e590-terms` is closed out: #558 brief 2** (medium; Ben's go: #558 issuecomment-7997771251; changes `02d`); dispatch text on the ticket (issuecomment-8035739452); merges from 2027-01-08. **Brief 3** (low) after #879. A dispatch needs Ben's go in the session that starts it.
6. **#857** (medium; Ben's go: issuecomment-8036681896) after #558 brief 2. It removes a workflow file, so the planner reads the PR and Ben's word merges it.
7. **`scripts/run_pipeline.py`, one builder at a time, after #879:** #909 (low, before #484; it may go under the low-tier trial), then #789 (medium; Ben's go: #789 issuecomment-8035215140; PR #901 of the app lane merges only together with it), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
8. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** nothing now; after a reset by his own hand, the `session-dispatch` command typed again. Coming: the merge word for PR #928, and #590's open questions.
- **On `e879-hand-load`:** its message that PR #928 is green, or a park.
- **On a free slot:** #558 brief 2, then #857.
- **On the planner:** the reset of this session, and its read of PR #928 (issuecomment-8038436873), which it answers at its next start.
- **Behind other tickets:** #906 (low, held until #392 has split `01a`), #790 (after #789), #484 (after #909's F6 and #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e879-hand-load`, session `d7f7ac36-acd9-48cf-9bbc-cb745391a88f`, #879, PR #928 at `667cfd6`: dispatched by this session on 2026-12-24 at 16:33 UTC, medium, no profile, not heavy. It replaces session `4f792aa6`, stopped.
- `e590-terms`, session `07a878cc-ceaa-4d25-ae8d-ab71713637c1`, #590, profile research, dispatched by the lane's fifth session on 2026-12-24 at `8cfd1a9`: ended, to be closed out.
- `e826-migration-order`, session `429661fe-6ced-4d33-af56-dc498dda2096`: done, worktree and branch gone; `claude rm` was not run, since the script printed no `removed`.

### Peers

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-builder-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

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
- 2026-12-24: Ben's ruling, by button: the hand load reads the time in a download's name as Central (PR #928 issuecomment-8038479575).
- 2026-12-24: the manager's call: dff-app-manager's point on `02e` stays out of PR #928 and goes on the follow-up ticket (#879 issuecomment-8039600571).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor starts at 4,096 MB, so the manager checks the 7 GB by hand. One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured in the seventh session (#633 issuecomment-8039778634): about 90,000 tokens before any read, 163,000 after the start-up turn, 215,000 at the first dispatch. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Who made a reset takes one short look: the first user record of the chat has `origin` `human` when the start line was typed here, and `peer` with the sender's `local_` id when a session sent it.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder. The state worktree needs its own light `.venv` for the commit hook; it has one.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- `check_pii.py` refuses a file outside its repository. Check a comment's text before it is posted, never in the same batch: the seventh session posted one beside its own check (checked after, clean).
- Never `cd` into a builder's worktree: it moves this session there. After that a Write into the worktree of `state/dff-etl-manager` was refused as another session's worktree, so the seventh session saved from a clone of its own. That worktree's branch is therefore behind: run `git merge --ff-only origin/state/dff-etl-manager` in it before the next save.
