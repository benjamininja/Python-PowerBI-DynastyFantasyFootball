# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-23, about 19:42 UTC, session `0ca37535-c1a6-4bd7-8b95-29016b09ab57`, started after a clear of `96abe9ff`; no compact since at this save. Current block: 52 lines, 5781 bytes. Read list not measured in full; `GOAL-RUN.md` alone is 31687 bytes. Worktrees (closeout list): merged and still there 1; open PR 2; locked 4; refused for another reason 4; loose merged branches 1. None of these is a finished builder of this lane.

### Next (in order)

1. **`session-dispatch`**: Ben typed it in session `0ca37535` on 2026-12-23. A compact keeps that; after a clear he types it again before any dispatch, merge, resume or closeout.
2. **#867**, PR #905 at `c12b648` (builder `a867-team`, done and idle): every check that ran is SUCCESS and `CLEAN`; the files are the brief's. The branch's own commit is 1,057 lines, so two cold passes at high by `pr-code-reviewer` run since about 19:40Z, limited to `2f7faa9..c12b648`. The export at this head passes: 34 valid JSON files, 392 figures equal `fact_team_cap`, each team's charges add up to its `dead_money` (difference 0). **Next:** merge both passes into one list, rule each finding, post it on PR #905; for a blocking one, the round; the `security-review` skill on the page. If the passes were lost, start both again. It merges after PR #887, on Ben's word, with one line to dff-etl-manager first (#558 brief 5 may change `docs/data_model.yml` too). The second of it and PR #901 to merge takes `main` in.
3. **#788**, PR #901 at `eec3371`: every check that ran is SUCCESS and `CLEAN` (read 19:24Z); F1 and F2 closed after the re-check (PR #901 issuecomment-8005606926). **Not Green yet:** the export at this head and the `security-review` skill on the page are left; both are read again at the head that merges. Review tokens: 197,710, 151,343 and 83,884. It merges after PR #887 and together with #789 (etl lane), on Ben's word. `a788-review` ended its turn and is idle; it is closed out only after the merge.
4. **PR #887** (#682): taken over from dff-builder-manager on 2026-12-23. What is left: PR #887 issuecomment-8002774072. In order:
   - advisories F1 and F5 (PR #887 issuecomment-7996060247), advised before owners use the page; they hold no merge. Not decided yet who fixes them. A fix makes a new head, where Green and the review are read again;
   - at the head that merges: `export_static.py --out _site`, and the security review of the page;
   - the merge, from 2027-01-08 (ADR-0026), on Ben's word for that head;
   - then one line to dff-builder-manager: #633 waits on it, and #895 after that.
5. **#663**: held, not dispatched (#663 issuecomment-8004971749). The planner splits it into a database half (etl lane) and a page half (this lane), and asks Ben's go again for the new briefs.
6. **Later, in the planner's order** (#884 issuecomment-7998651855): #868 after #867 and before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February).

### Waiting

- **On Ben:** nothing now. Coming later: his word to message or close out `b682-choices`. No queue entry is raised.
- **On the planner:** the split of #663; the routing rule between the etl and app lanes, to be settled on #884. Until then: one line to the planner before a dispatch whose ticket changes files in the etl lane's folders beyond what its brief names.

### In flight

- `a867-team` (#867, medium), session `65728772-a014-482a-8c36-3774a4014515`, branch `worktree-a867-team`, from `2f7faa9`; started 19:23Z by this session.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, pushed at `eec3371`. Ben allows this session its messages, and its closeout after PR #901 merges.
- `b682-choices` (#682, medium) was not in the list of running sessions on 2026-12-23.
- PR #887: head `2f7faa9`, every check that ran is SUCCESS, no conflict (read 2026-12-23). Gate: 2027-01-08 and Ben's word.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each dispatch: free memory on the PC, floor 7 GB after the start; the script's own floor grows with the project's live builders. Read 2026-12-23 at 19:24Z, after `a867-team` started: 11.3 GB. Then the ticket's text and comments again.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module or a clean environment.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell (seen on PR #887).
- Before each merge: the `tests` run on `main`'s newest commit has finished green.
- By 2027-01-18: the no-go trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben: merge PR #898 at `25768e2` (done); this session may message `a788-review` and close it out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
