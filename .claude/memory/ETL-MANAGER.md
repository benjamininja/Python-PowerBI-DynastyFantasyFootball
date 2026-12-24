# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-24, 20:56 UTC, session `1d3e319d-5808-4671-be8e-79973359aa18`, the lane's thirteenth. Every line of this block was checked against its record between 20:00 UTC and this save, and dff-planner read it a second time. Not measured again: the memory and token figures under Reference. **Prepared for its clear; no new work is taken.** Ben has ended the day, and no session is reset until Ben gives the word again (#884 issuecomment-8044576635). **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-24, at about 19:08 UTC. It carries over a reset by dff-planner and no other (`session-rules`, `references/reset.md`). No compact since the last clear; past 270,000 tokens. No background command or agent runs. The chat's folder is the main checkout. Current block: 52 lines, 8,617 bytes. Read list: about 44,900 bytes, the queue file included, plus this block.

### Next (in order)

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876).

1. **#879, PR #928 at `0f19dd0`: start here, with the check of N1.** Open, no conflict, every CI check passed. The fix keeps to dff-planner's limit: `02e`, `write_table_checked`, `write_checked` and their tests (the answer: PR #928 issuecomment-8044368771; the planner's read, no breach: issuecomment-8043795867). In order: (a) a fresh `pr-code-reviewer` checks N1 only. Its packet names the ruleset `mrp-dff-code-review` and, as further rulesets, the files of the cap-ledger-auditor and the supabase-auditor; (b) the ruling and the re-proof on the PR; (c) Ben's word by button, for the merge and for the close-out of `e879-hand-load`, which an earlier session started. The PR changes `scripts/run_pipeline.py`. The question says how F10 was solved (a download name with no time sets no date) and that F1 makes Ben save a fresh roster reply (`04r`) on the PC before each load; (d) the merge and the close-out; (e) the follow-up ticket, `Tier: unset`, which stands before the first real write: F15 first, then F14, F17 and the line that a load starts after that day's Daily Run has ended. F4 goes to Ben with his decision on leaving the shadow; until then the load stays in shadow.
2. **#558 brief 2, PR #938 at `87f4678`: it goes back for one fix** (issuecomment-8044509234: F1 and F2 closed, N1 upheld). Open, no conflict, every CI check passed. In order: (a) a fresh `e558-leg-season` goes on from the branch, on the same go (#558 issuecomment-8040816381), and fixes N1 and N3 as dff-planner answered (PR #938 issuecomment-8044794113), with N2 in passing. N1: in `etl_minor_eligibility`, a player the season's own list cannot place keeps his last verdict from the season before. N3: a player off the last 2026-27 list takes `2nd`; one on it and off a 2027-28 list takes `1st`. The note in ADR-0024 takes both; (b) a fresh `pr-code-reviewer` checks only N1 and N3, its packet naming `mrp-dff-code-review` and the cap-ledger-auditor's file. The PR has 580 changed lines: at 600 or more, two cold full passes are due; (c) the re-proof, then the builder is stopped, and its worktree and its PR stay; (d) Ben's merge word by button, from 2027-01-08 to 2027-02-28 (ADR-0024; #558 issuecomment-7997687634). dff-planner asks Ben at its next start whether the PR still waits for 2027-01-08.
3. **`scripts/run_pipeline.py`, one builder at a time, after #879:** #909 (low; it may go under the low-tier trial), then #789 (medium; Ben's go: #789 issuecomment-8035215140; it merges together with PR #901 of the app lane, open and in conflict), then #558 brief 5 (merges by 2027-01-31), then #683 (low), then #719 with #720 (medium; Ben's go is needed).
4. **Beside that chain, sharing no file with it:**
   - **#857,** once PR #928 is merged (medium; Ben's go: issuecomment-8036681896). Copy its text (issuecomment-8043417324) to a file. Correct its lines that say PR #928 is open, and check the rest against `main`, before it is used. Then the dry run, Ben's button to start it now, the dispatch line, the apply. It removes a workflow file, so the planner reads the PR and Ben's word merges it.
   - **#947** (low; the ruling is in its body: a day after the last period gets the week `POST`).
   - **#521** (medium; Ben's go of 2026-11-12: issuecomment-6836267830; #515, which it waited on, is closed). It drops a column by a migration, so it needs this lane's turn, and Ben runs the migrate workflow.
5. **#558 brief 3** (low) after #879. **#484** (low) after #909. **#790** (medium) after #789, and Ben's go is asked again.
6. **#391** (medium) after the chain of item 3, then #392, #393 to #395, and #906 (held until #392 has split `01a`).
7. **#590:** no answer yet since the findings were checked (issuecomment-8040380496). dff-planner says whether the host `fantasycalc.com` is added, and brings question 1 to Ben. Questions 2, 3 and 5 are Ben's, and so is any removal of rows.

### Waiting

- **On Ben:** nothing now. Coming: the word for PR #928 and its builder, the start of #857, the go for #719 with #720, and #590's questions 2, 3 and 5.
- **On dff-planner:** whether PR #938 still waits for 2027-01-08; the host and question 1 on #590; the place of #551, #553 and #559, which the new order does not name.
- **Behind other tickets:** #522 and #523 wait on #473 brief 4, and #523 on #521 too. #111 is held until #523 and #789 are merged. #473 (the baseline) comes after the rollover; its parked work is draft PR #827, in conflict with `main`. #396 waits for February 2027, #403 for July 2027.

### In flight

Both builders have ended their turns. Their worktrees are clean and level with their branches on GitHub.

- `e879-hand-load`, session `3fcd1ce5-062d-4a4b-a8bb-74d6b8765d62`, #879, PR #928 at `0f19dd0`: dispatched by the lane's twelfth session on Ben's go (#884 issuecomment-7997219948), medium, no profile, not heavy. Its PR waits only for the check of N1 and the merge word, so no fresh builder is due.
- `e558-leg-season`, session `8bfa8987-bdd0-485e-b80e-2ecaddd907a4`, #558 brief 2, PR #938 at `87f4678`: dispatched by the lane's eleventh session, medium, no profile, not heavy. A fresh builder takes its place on the same branch, with `-NoSetup`, at the next start.

### Peers

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-builder-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This chat's own app id: `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- For the planner's count on #746 by 2027-01-18: this lane made 1 no-go dispatch, #900, merged as PR #916; nothing went wrong.
- count of worktrees, 2026-12-24 20:00 UTC: merged and still there 0; no commit of its own 1; unknown 0; open PR 2; locked 3; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: merged 0; open PR 0; tip differs from its merged PR's head 0; PR closed without a merge 0; no PR 0; could not be checked 0. The one with no commit of its own was `goal-run-trim`, the general manager's; it now has `d979ff8` and draft PR #948.

### Decided since the last merged state PR

What is done and merged was taken out on 2026-12-24; each stands on its ticket or PR. What still steers open work:

- 2026-12-24: Ben's ruling, by button: the hand load reads the time in a download's name as Central (PR #928 issuecomment-8038479575).
- 2026-12-24: Ben's answer on F2 of PR #938, by button in dff-planner's chat: while no 2027-28 eligibility list exists, the last 2026-27 list decides whether a `Minor` is still one. In the same comment dff-planner accepts that a season is held by its Roster State or preseason rows (PR #938 issuecomment-8043276371).
- 2026-12-24: dff-planner's answers on N1 and N3 of PR #938, each from a rule of Ben's that already stands (PR #938 issuecomment-8044794113).
- 2026-12-24: dff-planner's form for N1 of PR #928: `02e` checks the stored ledger date in its own write and builds once more; a run and a load get no shared lock (PR #928 issuecomment-8043795867).

## Reference

- The order of every lane: #884 issuecomment-8046088876. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the dispatch script holds the floor itself, 7,168 MB at every count (its default; `.claude/dispatch.json` sets none). One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured on #633 (issuecomment-8039778634, issuecomment-8040382382): about 90,000 tokens before any read, and the limit at the first dispatch or before it, in the seventh to the thirteenth session. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- `check_pii.py` refuses a file outside its repository. Check a comment's text before it is posted, never in the same batch.
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves go from a small clone of `state/dff-etl-manager` in the session's scratchpad** (sparse: `.claude/memory` and `scripts`). After a clear the write guard counts the folder of that branch's worktree as another session's and refuses a write there. The clone has no commit hook, so run its `scripts/check_pii.py` on each file by hand. Comment files are written there too, in `builder-state/`. The old worktree is level with `b2a7994` and is not used.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
