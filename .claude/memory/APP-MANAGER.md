# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-23, about 19:20 UTC, session `0ca37535-c1a6-4bd7-8b95-29016b09ab57`, started after a clear of `96abe9ff`; no compact since. Current block: 54 lines, 5616 bytes. Read list not measured in full; `GOAL-RUN.md` alone is 31687 bytes.

### Next (in order)

1. **`session-dispatch`**: Ben has not typed it in session `0ca37535` yet. It comes before any dispatch, merge, resume or closeout.
2. **#279**, PR #898: Green, and **Ben gave the merge word for `25768e2`** (PR #898 issuecomment-8005552729). **Next, once item 1 is done:** read the PR's Green and `main`'s newest `tests` run once more, merge, read `main` after, close out `a279-nextcap`, `claude rm`. Dispatched without a separate go under the trial (#746): did not go wrong.
3. **#788**, PR #901 at `eec3371`: the builder says F1 and F2 are fixed; a fresh re-check at high runs since 19:16Z (PR #901 issuecomment-8005553481). `app-browser` passes; `tests` and `storage-pg` were not finished. Then: the ruling on F1 and F2; the export at this head; the `security-review` skill on the page. The first review's tokens: 197,710 and 151,343. It merges after PR #887 and together with #789 (etl lane), on Ben's word. If the builder's context is full, a fresh builder takes the branch over, on Ben's word.
4. **PR #887** (#682): taken over from dff-builder-manager on 2026-12-23. What is left: PR #887 issuecomment-8002774072. In order:
   - advisories F1 and F5 (PR #887 issuecomment-7996060247), advised before owners use the page; they hold no merge. Not decided yet who fixes them. A fix makes a new head, where Green and the review are read again;
   - at the head that merges: `export_static.py --out _site`, and the security review of the page;
   - the merge, from 2027-01-08 (ADR-0026), on Ben's word for that head;
   - then one line to dff-builder-manager: #633 waits on it, and #895 after that.
5. **#867** (medium): ready (#867 issuecomment-8003680609), held by memory and the builder count. Ben's go is in #884 issuecomment-7997219948. From PR #887's branch. Its brief changes one sentence of `docs/data_model.yml`: ask dff-etl-manager for the turn before the dispatch. It shares four files with #788; the second of the two PRs to merge takes `main` in.
6. **#663**: held, not dispatched (#663 issuecomment-8004971749). The planner splits it into a database half (etl lane) and a page half (this lane), and asks Ben's go again for the new briefs.
7. **Later, in the planner's order** (#884 issuecomment-7998651855): #868 after #867 and before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February).

### Waiting

- **On Ben:** the typed `session-dispatch` command. Coming later: his word to message or close out `b682-choices`. No queue entry is raised.
- **On the planner:** the split of #663; the routing rule between the etl and app lanes, to be settled on #884. Until then: one line to the planner before a dispatch whose ticket changes files in the etl lane's folders beyond what its brief names.

### In flight

- `a279-nextcap` (#279, low), session `37a57f8f-12e2-41e3-ab55-965874a5bd85`, branch `worktree-a279-nextcap`, clean and pushed at `25768e2`; stopped on 2026-12-23, its worktree stands. Ben allows this session its messages and closeout.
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

- Before each dispatch: free memory on the PC, floor 7 GB after the start; the script's own floor grows with the project's live builders. Read 2026-12-23 at 19:15Z: 11.2 GB. Then the ticket's text and comments again.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module or a clean environment.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell (seen on PR #887).
- Before each merge: the `tests` run on `main`'s newest commit has finished green.
- By 2027-01-18: the no-go trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben: merge PR #898 at `25768e2`; this session may message and close out `a279-nextcap` and `a788-review` (PR #898 issuecomment-8005552729).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- F1 to F3 of PR #898 fixed before Ben is asked, by the planner's ruling (PR #898 issuecomment-8004908098).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
