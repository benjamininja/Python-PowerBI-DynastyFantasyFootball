# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-25, 14:15 UTC, session `eb8778b0-3325-4828-89f6-c034d140af47`, the lane's sixteenth. Working, not prepared. No compact since the last clear. **Ben's `session-dispatch` word:** Ben typed the command in this chat on 2026-12-25, in this session. It carries over a reset by dff-planner and no other (`session-rules`, `references/reset.md`). The chat's folder is the main checkout. Current block: 53 lines, about 7,827 bytes. Read list: about 45,100 bytes, the queue file included, plus this block.

### Next (in order)

The order is dff-planner's of 2026-12-24 (#884 issuecomment-8046088876), with #953 and #954 of today added where they share no file.

1. **#558 brief 2, PR #938: one blocking finding, R1, is with its builder** (the list out of both passes: PR #938 issuecomment-8068391548). In order: (a) the builder's answer; (b) a fresh `pr-code-reviewer` checks R1 only, on a packet that names `mrp-dff-code-review` and the cap-ledger-auditor's file; (c) the re-proof on the PR; (d) Ben's word by button, for the merge and for the close-out of `e558-leg-season`. The January 8 date is lifted (issuecomment-8066720328); that is no merge word. Follow-up of its advisories: #967.
2. **#879, PR #928: N2 is with its builder,** started today (#879 issuecomment-8068391539). In order: (a) its answer on the PR; (b) a fresh `pr-code-reviewer` checks N2 only, on a packet that names the same two rulesets; (c) the re-proof on the PR; (d) Ben's word by button, for the merge and for the close-out. The PR changes `scripts/run_pipeline.py`. The question says how F10 was solved (a download name with no time sets no date) and that F1 makes Ben save a fresh roster reply (`04r`) on the PC before each load; (e) the merge and the close-out; (f) the follow-up ticket, `Tier: unset`, which stands before the first real write: F15 first, then F14, F17 and the line that a load starts after that day's Daily Run has ended. F4 goes to Ben with his decision on leaving the shadow; until then the load stays in shadow.
3. **#953** (low; Ben's go stands in the ticket): ready, and waits only for a builder slot. dff-planner's answer: the ten alias rows stay, so the script gets `fact_rookie_rankings` only, and `CONTRIBUTING.md` goes with #954. The dry run of the dispatch passed today as `e953-removed-sources`, `venv: light`; post the dispatch line first. Two files, so it merges on Green alone. The run of the script on the database is Ben's, or on his word by button: the dry run first. Then the table is looked for in the next data PR: 422 rows, none of the three names. **#954** (low, the same go) starts once #953 is closed; Ben's word merges it.
4. **#959** (medium; needs Ben's go), on `main` by 2027-01-31. Tests only; it may go beside item 5. PR #952 is merged, so nothing blocks it.
5. **`scripts/run_pipeline.py`, one builder at a time, after PR #928:** #909 (low; its text is ready in #909 issuecomment-8067844595, and it may go under the low-tier trial), then #789 (medium; Ben's go: #789 issuecomment-8035215140; it merges together with PR #901 of the app lane, open and in conflict), then #558 brief 5 (merges by 2027-01-31), then #683 (low), then #719 with #720 (medium; Ben's go is needed).
6. **Beside that chain, sharing no file with it:**
   - **#857,** once PR #928 is merged (medium; Ben's go: issuecomment-8036681896). Copy its text (issuecomment-8043417324) to a file. Correct its lines that say PR #928 is open, and check the rest against `main`, before it is used. Then the dry run, Ben's button to start it now, the dispatch line, the apply. It removes a workflow file, so the planner reads the PR and Ben's word merges it.
   - **#521** (medium; Ben's go of 2026-11-12: issuecomment-6836267830), **after #857:** it changes `notebooks/04a_fantrax_weekly_scrape.py` as #857 does, and `docs/data_model.yml`. It drops a column by a migration, so it needs this lane's turn, and Ben runs the migrate workflow. Its own text lets nothing switch before 2027-01-07.
7. **#558 brief 3** (low) after #879. **#484** (low) after #909. **#790** (medium) after #789, and Ben's go is asked again.
8. **#391** (medium) after the chain of item 5, then #392, #393 to #395, and #906 (held until #392 has split `01a`).

### Waiting

- **On Ben:** nothing now. Coming: the word for PR #938 and for PR #928, each with its builder; the run of #953's script; the go for #959; the start of #857; the go for #719 with #720.
- **On dff-planner:** the tier of #967; its no, if any, to the third case of N3 (#558 issuecomment-8066748682); the place of #551, #553 and #559, which the order does not name.
- **Behind other tickets:** #522 and #523 wait on #473 brief 4, and #523 on #521 too. #111 is held until #523 and #789 are merged. #473 (the baseline) comes after the rollover; its parked work is draft PR #827, in conflict with `main`. #396 waits for February 2027, #403 for July 2027.

### In flight

- `e558-leg-season`, session `9ec659e2-3f62-45b7-bc41-381f3ed89147`, #558 brief 2, PR #938 at `bf1b004`: medium, no profile, not heavy. Works on R1. It was at about 200,000 tokens before this round. Dispatched before Ben's clear of 2026-12-25, so its close-out needs his word.
- `e879-hand-load`, session `f517b5a7-d75a-4544-8511-ade0ddb7a944`, #879, PR #928 at `0f19dd0`: medium, no profile, not heavy, no setup. Works on N2. Dispatched by this session.
- No review runs. Both builder slots are in use.

### Peers

dff-planner (this lane's planner, app id `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`; it started this session), dff-builder-manager (`local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`), dff-app-manager (`local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`), tools-builder-manager, tools-owner-queue-manager. This chat's own app id: `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826 (closed).
- At each merge of a migration: read the advisors right before and right after, and compare the two reads; no baseline is kept (#884 issuecomment-8045324747).
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule). At this save it still ran at `3ef6367`, the merge of PR #952.
- For the planner's count on #746 by 2027-01-18: this lane made 2 no-go dispatches, #900 (PR #916) and #947 (PR #952), both merged, and nothing went wrong.
- count of worktrees, 2026-12-25 14:15 UTC: merged and still there 0; no commit of its own 0; unknown 0; open PR 4; locked 3; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: 0 in every bucket.

### Decided since the last merged state PR

What still steers open work:

- 2026-12-25: Ben's answers in dff-planner's chat: "Lift the date (Recommended)" for PR #938 (issuecomment-8066720328), and "Remove all three (Recommended)" for the hand-kept rookie ranks (#590, now #953 and #954).
- 2026-12-24: Ben's ruling, by button: the hand load reads the time in a download's name as Central (PR #928 issuecomment-8038479575).
- 2026-12-24: Ben's answer on F2 of PR #938, by button in dff-planner's chat: while no 2027-28 eligibility list exists, the last 2026-27 list decides whether a `Minor` is still one. In the same comment dff-planner accepts that a season is held by its Roster State or preseason rows (PR #938 issuecomment-8043276371).
- 2026-12-24: dff-planner's answers on N1 and N3 of PR #938, each from a rule of Ben's that already stands (PR #938 issuecomment-8044794113).
- 2026-12-24: dff-planner's form for N1 of PR #928: `02e` checks the stored ledger date in its own write and builds once more; a run and a load get no shared lock (PR #928 issuecomment-8043795867).

## Reference

- The order of every lane: #884 issuecomment-8046088876. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the dispatch script holds the floor itself, 7,168 MB at every count (its default; `.claude/dispatch.json` sets none). One builder holds about 450 MB. Two builders at once at most.
- Start-up, measured on #633 (issuecomment-8039778634, issuecomment-8040382382): about 90,000 tokens before any read, and the limit at the first dispatch or before it, in the seventh to the thirteenth session. In the fifteenth it came with three reviews started and no dispatch made. So read a reference only when a step needs it: `dispatch.md` for a dispatch, `code-review.md` for a review, `parking.md` for a park, `manager.md` for a merge. Ask `gh issue list` for number, tier and title only: the full form is 46 KB.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
- `check_pii.py` refuses a file outside its repository. Check a comment's text before it is posted, never in the same batch.
- Never `cd` into a builder's worktree: it moves this session there.
- **State saves go from a small clone of `state/dff-etl-manager` in the session's scratchpad** (sparse: `.claude/memory` and `scripts`). After a clear the write guard counts the folder of that branch's worktree as another session's and refuses a write there. The clone has no commit hook, so run its `scripts/check_pii.py` on each file by hand. Comment files are written there too, in `builder-state/`. The old worktree is level with `b2a7994` and is not used.
- A builder's push form: `git push -u origin <branch>`. `git push origin HEAD` is refused by the builders' settings (#879 issuecomment-8040381383).
- A reviewer packet also allows `git cat-file -p` and `git status`: Git Bash rewrites `origin/main:<path>` for a reviewer (PR #938 issuecomment-8042844408).
- `claude agents --json` in PowerShell 5.1: put the parsed list in a variable and loop over it. Piped straight to `Select-Object` it prints one empty row.
