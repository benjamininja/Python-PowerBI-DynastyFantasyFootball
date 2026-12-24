# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, about 15:05 UTC, by session `ded66ab8-4501-44bd-a3d3-3e63fae583f4`, **at work**. It compacted once since its last clear, on Ben's command after a full prep, so its next boundary is a clear. One background command runs: it waits for the `tests` runs on `fc67f79` and `000e27a` and the Pages deploy of `000e27a`. Current block: 67 lines, about 8,900 bytes. Read list not measured in full.

### Next (in order)

1. **`session-dispatch`** is invoked in this session. After a clear Ben types it again before any dispatch, merge, resume or closeout, and the builders below then count as an earlier session's.
   **Closeouts:** `a788-review` and `a867-team` were started by earlier sessions, so each needs his direct word (`GOAL-RUN.md`, Closing out another session's builder); `a788-review` has it, for after PR #901 merges.
2. **#682**, PR #887: merged as `000e27a` on Ben's word, builder `b682-choices` closed out, dff-builder-manager told (#633, then #895). Left: the results of the `tests` runs on `fc67f79` and `000e27a`, posted on PR #887 (issuecomment-8036657901 says why: the merge went in while `fc67f79`'s run was still going, Claude's miss). A red run comes first, before any other merge. Then Ben's smoke test, once the 2027 deadlines are in `ops.choice_deadline`; saving a choice is not yet tried live.
3. **#867**, PR #905 at `8c05cf6` (builder `a867-team`, stopped): reviews done, nothing blocking (PR #905 issuecomment-8034882421). **It conflicts with `main` since PR #887 merged** (eight files, most of them the choices page's). Next: Ben's word to resume `a867-team`, which takes `main` in; then Green is read again at the new head, one line goes to dff-etl-manager (#558 brief 5 may change `docs/data_model.yml` too), and Ben gives the merge word.
4. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review found nothing (issuecomment-8033896415). **It conflicts with `main` too** (seven files). It takes `main` in after PR #905 merges, so once. Then the export and Green at the new head. It merges together with #789 (etl lane; the planner asks dff-etl-manager to take it next), on Ben's word.
5. **#663**: held, not dispatched (#663 issuecomment-8004971749). The planner splits it into a database half (etl lane) and a page half (this lane), and asks Ben's go again for the new briefs.
6. **#868, research only:** posted (#868 issuecomment-8036522528), the planner asked to rule on its eight open questions; the comment marks questions 2, 4 and 5 as Ben's. No build before the ruling. This session did not check the comment's line references. Builder `a868-lists` is idle and can be closed out once the planner has ruled.
   **#915**, PR #920 at `f4e519c` (builder `a915-startup-slots`, idle): reviewed, nothing blocking, four advisory (PR #920 issuecomment-8036387399). Left: the planner's read (asked: F1, a draft whose last slot is skipped), the Green line, Ben's merge word. At closeout the worktree holds one untracked probe, `tests/test_probe_915.py`: read by the manager, it only prints counts; the script refuses until it is gone.
   **#924** (`Tier: unset`): Ben's request of 2026-12-24, the Team Overview: roster age on contract, cap room and one activity level. The planner scopes it, with four questions for Ben.
   **#917**: dispatched under the no-go trial (#917 issuecomment-8035980611), builder `a917-old-list`. PR #923 at `13f6ed3`, reported green by its builder. Left: one review pass at low (started next), the re-proof, Ben's word.
   Every merge here runs **without `--delete-branch`** (it removes the worktree past closeout's checks, tools #389 issuecomment-8035645691).
7. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **Ben asked, 2026-12-24, why the site shows only the trade tool:** answered in chat. The choices page is merged (PR #887); PRs #905 and #901 are not.
- **On Ben:** his word to resume `a867-team` for PR #905 (asked in chat). Coming later: the merge words of PRs #905, #901, #920 and #923.
- **On the planner:** the split of #663; its ruling on #868's find-out, once posted; its read of PR #920; a tier and a lane for #924 and #921; whether the trade page gets a link to `app.html` (all asked in one message).

### In flight

- `a915-startup-slots` (#915, medium), session `2adf1cde-76a2-4e54-8346-48bbde8e05e9`, branch `worktree-a915-startup-slots`, dispatched by this session, idle.
- `a917-old-list` (#917, low, no-go trial), session `9a6de4c0-07f4-43dc-ba27-baf3d0c2f8df`, branch `worktree-a917-old-list`, dispatched by this session, idle.
- `a868-lists` (#868, medium, research only), session `eda47106-f2a5-450a-945e-52da7c6d02d0`, branch `worktree-a868-lists`, dispatched by this session, idle, no change in its worktree.
- `a867-team` (#867, medium), session `65728772-a014-482a-8c36-3774a4014515`, branch `worktree-a867-team`, **stopped on Ben's word** to free memory, clean and pushed at `8c05cf6`, can be resumed. State-back on #867.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- Open PRs and their gates: #905 `8c05cf6`, `main` taken in and Ben's word; #901 `eec3371`, after #905 with #789; #920 `f4e519c`, the planner's read and Ben's word; #923 `13f6ed3`, its review, the re-proof and Ben's word.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each dispatch: the script's memory line (12.7 GB available on 2026-12-24 with three builders live), then the ticket's text and comments again.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module for `fastapi` (`APIRouter`, `Query`, `HTTPException`) and an output folder outside the repository.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- A builder's push: only a bare `git push` from its worktree or `git push -u origin <branch>` is allowed by its settings.
- `check_pii.py` refuses a file outside the repository: check a comment's text before it is posted, not after.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell (seen on PR #887).
- `closeout.py --branches --apply` now also deletes merged PRs' branches on GitHub (tools PR #424): its first apply run here needs Ben's word; only the dry run until then.
- Before each merge: the `tests` run on `main`'s newest commit has finished green. Read it in a call of its own and look at it, then merge in the next call: a guard chained into the merge command failed on 2026-12-24 (PR #887).
- No-go dispatches so far in this lane: #917 (2026-12-24), none marked wrong. By 2027-01-18: the no-go trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PR #887 merges at `38ea8d4` and `b682-choices` is closed out (both done).
- Ben, 2026-12-24, in this chat: `a867-team` is stopped and #868's research starts.
- Ben, 2026-12-24, by button in this chat: PR #911 merges and its builder is closed out (both done); #915 starts; `b682-choices` resumes.
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #911 (merged), PR #887, PR #905; PR #901 with #789.
- Ben, 2026-12-24, by button: `a867-team` and `b682-choices` resumed for their fixes (PR #887 issuecomment-8033895364); #908 dispatched (#908 issuecomment-8034045030). None is a merge word.
- Ben: merge PR #898 at `25768e2` (done); this session may message `a788-review` and close it out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
