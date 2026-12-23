# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-23, about 18:40 UTC, session `96abe9ff-344e-4e69-a2d1-50a9543680c0`, the lane's first session; no clear and no compact yet. Current block: 47 lines, 4076 bytes. Read list not measured in full; `GOAL-RUN.md` alone is 31687 bytes.

### Next (in order)

1. **Ben typed `session-dispatch`** in session `96abe9ff` on 2026-12-23. After a clear it is typed again before any dispatch, merge, resume or closeout.
2. **#279** (low): builder `a279-nextcap` runs since 2026-12-23 (issuecomment-8004341645), dispatched without a separate go under the trial to 2027-01-18: name it in the next report. When its PR is green: re-prove, code review, `export_static.py --out _site`, then Ben's word, since it changes `mouserat_trade-bud/` and an ADR.
3. **#788** (medium): ready, held only by memory. Dispatch as `a788-review` with `-Base origin/worktree-b682-choices`; the brief is the ticket's body, and a dry run passed on 2026-12-23. Look again when `a279-nextcap` or the etl lane's builder has ended. Ben's go: #884 issuecomment-7997219948. Its PR merges after PR #887 and together with #789 (etl lane).
4. **PR #887** (#682): taken over from dff-builder-manager on 2026-12-23. What is left: PR #887 issuecomment-8002774072. In order:
   - advisories F1 and F5 (PR #887 issuecomment-7996060247), advised before owners use the page; they hold no merge. Not decided yet who fixes them. A fix makes a new head, where Green and the review are read again;
   - at the head that merges: `export_static.py --out _site`, and the security review of the page;
   - the merge, from 2027-01-08 (ADR-0026), on Ben's word for that head;
   - then one line to dff-builder-manager: #633 waits on it, and #895 after that.
5. **#867** (medium): restated by the planner on 2026-12-23, so ready too; Ben's go in the same comment as #788. From PR #887's branch, after #788 has started and only if memory allows. It shares four files with #788; the second of the two PRs to merge takes `main` in.
6. **#663** (medium; Ben's go of 2026-11-24 on the ticket): not before the planner has restated it. It adds a migration: ask dff-etl-manager for the turn first.
7. **Later, in the planner's order** (#884 issuecomment-7998651855): #868 after #867 and before 2027-03-01; #664 after #663; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February).

### Waiting

- **On Ben:** nothing is asked. Coming later: his word to message or close out builder `b682-choices`, which an earlier manager session dispatched. No queue entry is raised.
- **On the planner:** the restated text of #663.

### In flight

- `a279-nextcap` (#279, low), session `37a57f8f-12e2-41e3-ab55-965874a5bd85`, branch `worktree-a279-nextcap`. No PR yet.
- `b682-choices` (#682, medium) was not in the list of running sessions on 2026-12-23.
- PR #887: head `2f7faa9`, every check that ran is SUCCESS, no conflict (read 2026-12-23). Gate: 2027-01-08 and Ben's word.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each dispatch: free memory on the PC, floor 7 GB after the start. Read 2026-12-23 after `a279-nextcap` started: 7.4 GB free, 42.0 of 43.9 GB committed. Then the ticket's text and comments again.
- Before each merge: the `tests` run on `main`'s newest commit has finished green.
- By 2027-01-18: the no-go trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Nothing yet. This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
