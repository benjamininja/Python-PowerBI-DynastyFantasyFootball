# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-24, 19:08 UTC, session `4d7ebe25-21b7-40ab-aff8-5271499edc62`, the lane's eleventh. **Prepared for its clear; no new work is taken.** It started a fresh `e558-leg-season` for the answer round on PR #938, and posted the checked dispatch text of #857. It passed 215,000 tokens just before that dispatch. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-24, shortly before 18:55 UTC, after a start line with no session tag. It carries over a reset by dff-planner and no other (`session-rules`, `references/reset.md`). No compact since its start. No background command or agent runs. The chat's folder is the main checkout. Current block: 57 lines, 9,332 bytes. Read list: about 45,400 bytes plus this block; of #164 and #166 only the resolutions are needed: nothing there changes a step below.

### Next (in order)

1. **#879, PR #928 at `5150e59`, every check green:** F11 and F12 are closed; the fix of F12 brought one new blocking finding, N1, upheld (PR #928 issuecomment-8043054856), so it is not Green. In order: (a) dff-planner gives its read and the form that closes N1 (the manager recommends the small one: `02e` reads the stored date again inside its own write); (b) the builder is told and fixes N1 once; (c) a fresh `pr-code-reviewer` checks N1 only, its packet naming the two auditors' files; (d) CI read once at the new head; (e) Ben's merge word by button (the PR changes `scripts/run_pipeline.py`), saying how F10 was solved and that F1 makes Ben save a fresh roster reply (`04r`) on the PC before each load, with the close-out of its builder; (f) one ticket, `Tier: unset`, which stands before the first real write: F4 (should a load survive a hold: a product choice for dff-planner), one lock for a run and a load (form b of N1), the rest of F5 and F12, F14, F15 and F17 (PR #928 issuecomment-8042117971). None of this lets the load leave shadow: that is parked with Ben.
2. **#558 brief 2, PR #938 at `c95d939`: the answer round is running** in the fresh `e558-leg-season` (dispatch line: #558 issuecomment-8043416278). It works from dff-planner's read (plan breach, narrow: it is F1) and Ben's answer on F2 (PR #938 issuecomment-8043276371). In order: (a) the builder posts its plan on #558, then answers F1 and F2 once on the PR; (b) a fresh reviewer re-checks those two. The PR then also changes `docs/adr/0024-season-rollover-2027.md`, so check the reviewer by the test in `GOAL-RUN.md`, "Green means all of": if that path is on no auditor's list, it is `pr-code-reviewer` with the cap-ledger-auditor's file named. At 600 lines or more a second cold pass is due (420 lines now); (c) dff-planner says whether the breach is closed; (d) the re-proof; (e) Ben's merge word by button, from 2027-01-08: with a file under `docs/adr/` it no longer merges on Green alone.
3. **The next free slot: #857** (medium; Ben's go, which names the order after #590 and #558 brief 2: issuecomment-8036681896). Its dispatch text is checked and posted, and its dry run passed: #857 issuecomment-8043417324. When one of the two builders below is closed out: copy that text to a file, run the dry run, ask Ben by button to start it now, post the dispatch line, apply. It removes a workflow file, so the planner reads the PR and Ben's word merges it. **#558 brief 3** (low) after #879.
4. **#590: the findings are checked** (#590 issuecomment-8040380496). dff-planner says whether the host `fantasycalc.com` is added, and brings question 1 to Ben; questions 2, 3 and 5 are Ben's, and so is any removal of rows. Nothing to do here until the planner answers.
5. **`scripts/run_pipeline.py`, one builder at a time, after #879:** #909 (low, before #484; it may go under the low-tier trial), then #789 (medium; Ben's go: #789 issuecomment-8035215140; PR #901 of the app lane merges only together with it), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
6. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** the clear, then the `session-dispatch` command. Coming: the merge word for PR #928, the go to start #857, and #590's questions 2, 3 and 5.
- **On the planner:** its read of PR #928 (asked in issuecomment-8038436873) and the form that closes N1 (issuecomment-8043054856); the host question on #590.
- **On a builder:** `e558-leg-season`, its answer to F1 and F2 on PR #938.
- **Behind other tickets:** #906 (low, held until #392 has split `01a`), #790 (after #789), #484 (after #909's F6; #413's first live run is done: #413 issuecomment-8042843195), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e879-hand-load`, session `d7f7ac36-acd9-48cf-9bbc-cb745391a88f`, #879, PR #928 at `5150e59`: dispatched by the lane's seventh session on 2026-12-24 at 16:33 UTC, medium, no profile, not heavy. Idle; it waits for the form that closes N1.
- `e558-leg-season`, session `8bfa8987-bdd0-485e-b80e-2ecaddd907a4`, #558 brief 2, PR #938 at `c95d939`: dispatched by the lane's eleventh session on 2026-12-24 at about 19:02 UTC, on Ben's word for brief 2 (#558 issuecomment-8040816381), medium, no profile, `-NoSetup` (its light `.venv` is there), not heavy. Working. It takes the place of session `8c4dc445-0542-46b8-afa7-a3543622c7d5`, which has ended.

### Peers

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-builder-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- For the planner's count on #746 by 2027-01-18: this lane made 1 no-go dispatch, #900 on 2026-12-24, merged, nothing went wrong.
- count of worktrees, 2026-12-24 19:03 UTC: merged and still there 0; no commit of its own 0; unknown 0; open PR 3; locked 3; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: merged 1; open PR 0; tip differs from its merged PR's head 0; PR closed without a merge 0; no PR 0; could not be checked 0. The merged loose branch is the general manager's sweep.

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
- 2026-12-24: Ben's answer on F2 of PR #938, by button in dff-planner's chat: while no 2027-28 eligibility list exists, the last 2026-27 list decides whether a `Minor` is still one (PR #938 issuecomment-8043276371).
- 2026-12-24: dff-planner accepts the deviation the builder of PR #938 named: a season is held by its Roster State or preseason rows (the same comment).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor starts at 4,096 MB, so the manager checks the 7 GB by hand. One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured on #633 (issuecomment-8039778634, issuecomment-8040382382): about 90,000 tokens before any read, and the limit at the first dispatch or before it, in the seventh to the eleventh session. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder. The state worktree needs its own light `.venv` for the commit hook; it has one.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- `check_pii.py` refuses a file outside its repository. Check a comment's text before it is posted, never in the same batch: the seventh session posted one beside its own check (checked after, clean).
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves go from a small clone of `state/dff-etl-manager` in the session's scratchpad.** After a clear the write guard counts the folder of that branch's worktree as another session's and refuses a write there. The clone has no commit hook, so run its `scripts/check_pii.py` on each file by hand. Comment files are written there too, in `builder-state/`. The old worktree is level with `b2a7994` and is not needed.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
