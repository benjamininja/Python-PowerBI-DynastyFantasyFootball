# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-23, about 18:59 UTC, session `96abe9ff-344e-4e69-a2d1-50a9543680c0`, the lane's first session; no clear and no compact yet. Current block: 49 lines, 4824 bytes. Read list not measured in full; `GOAL-RUN.md` alone is 31687 bytes.

### Next (in order)

1. **Ben typed `session-dispatch`** in session `96abe9ff` on 2026-12-23. After a clear it is typed again before any dispatch, merge, resume or closeout.
2. **#279**, PR #898: the planner read `bf95696`, no breach, and ruled F1, F2 and F3 fixed in this PR within the limits of PR #898 issuecomment-8004908098. `a279-nextcap` was resumed for it on 2026-12-23. At the new head: check the change is only those three files, read CI, run the export check, post. The planner's read then still holds. Then ask Ben's merge word by button, then merge, closeout, `claude rm`. Dispatched without a separate go under the trial: not gone wrong so far.
3. **#788** (medium): builder `a788-review` runs since 2026-12-23 (issuecomment-8004873888), from PR #887's branch. When its PR is green: re-prove, code review, export, security review. It merges after PR #887 and together with #789 (etl lane), on Ben's word.
4. **PR #887** (#682): taken over from dff-builder-manager on 2026-12-23. What is left: PR #887 issuecomment-8002774072. In order:
   - advisories F1 and F5 (PR #887 issuecomment-7996060247), advised before owners use the page; they hold no merge. Not decided yet who fixes them. A fix makes a new head, where Green and the review are read again;
   - at the head that merges: `export_static.py --out _site`, and the security review of the page;
   - the merge, from 2027-01-08 (ADR-0026), on Ben's word for that head;
   - then one line to dff-builder-manager: #633 waits on it, and #895 after that.
5. **#867** (medium): ready (#867 issuecomment-8003680609), held by memory and the builder count. Ben's go is in #884 issuecomment-7997219948. From PR #887's branch. Its brief changes one sentence of `docs/data_model.yml`: ask dff-etl-manager for the turn before the dispatch. It shares four files with #788; the second of the two PRs to merge takes `main` in.
6. **#663**: held, not dispatched (#663 issuecomment-8004971749). The planner splits it into a database half (etl lane) and a page half (this lane), and asks Ben's go again for the new briefs.
7. **Later, in the planner's order** (#884 issuecomment-7998651855): #868 after #867 and before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February).

### Waiting

- **On Ben:** nothing is asked. Coming later: his word to message or close out builder `b682-choices`, which an earlier manager session dispatched. No queue entry is raised.
- **On the planner:** the split of #663; the routing rule between the etl and app lanes, to be settled on #884. Until then: one line to the planner before a dispatch whose ticket changes files in the etl lane's folders beyond what its brief names.

### In flight

- `a279-nextcap` (#279, low), session `37a57f8f-12e2-41e3-ab55-965874a5bd85`, branch `worktree-a279-nextcap`, runs again on the three fixes.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`. No PR yet.
- `b682-choices` (#682, medium) was not in the list of running sessions on 2026-12-23.
- PR #887: head `2f7faa9`, every check that ran is SUCCESS, no conflict (read 2026-12-23). Gate: 2027-01-08 and Ben's word.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each dispatch: free memory on the PC, floor 7 GB after the start; the script's own floor grows with the project's live builders. Read 2026-12-23 after `a788-review` started: 9.6 GB. Then the ticket's text and comments again.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module or a clean environment.
- Before each merge: the `tests` run on `main`'s newest commit has finished green.
- By 2027-01-18: the no-go trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Nothing yet. This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
