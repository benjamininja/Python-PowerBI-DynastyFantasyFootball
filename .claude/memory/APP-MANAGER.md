# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 12:52 UTC, by session `753f862a-0ea0-4cb3-b9b3-f8a2a2ffbb17`; no compact since its clear. `session-dispatch` not typed yet. Current block: 53 lines, 6139 bytes. Read list not measured in full.

### Next (in order)

1. **`session-dispatch`**: Ben types it in the new session before any dispatch, merge, resume or closeout. **Both builders below were started by earlier sessions,** so a message to one or its closeout needs his direct word there, per builder (`GOAL-RUN.md`, Closing out another session's builder): ask once, by button.
2. **#867**, PR #905 at `c12b648` (builder `a867-team`, done and idle): CI, the export and the code review pass, with no blocking finding and four advisory (PR #905 issuecomment-8006317299). The security review of the page at this head ran on 2026-12-24: no high or medium finding; its line on the PR is still to be posted, after `session-dispatch`. **Not Green yet. Next:** F1 to F4 are all fixed in one new head, with the tests the ruling names (PR #905 issuecomment-8033471594; F3: this season and the next only, #907 is backlog). Planned for `a867-team`, after `session-dispatch`; Ben's word for that builder is given (2026-12-24). At the new head Green, the review and the security review are read again. It merges after PR #887, on Ben's word, with one line to dff-etl-manager first (#558 brief 5 may change `docs/data_model.yml` too). The second of it and PR #901 to merge takes `main` in.
3. **#788**, PR #901 at `eec3371`: every check that ran is SUCCESS and `CLEAN` (read 19:24Z); F1 and F2 closed after the re-check (PR #901 issuecomment-8005606926). The security review of the page at this head ran on 2026-12-24: no high or medium finding; its line on the PR is still to be posted, after `session-dispatch`. **Not Green yet:** the export at this head is left; both are read again at the head that merges. Review tokens: 197,710, 151,343 and 83,884. It merges after PR #887 and together with #789 (etl lane), on Ben's word. `a788-review` ended its turn and is idle; it is closed out only after the merge.
4. **PR #887** (#682): taken over from dff-builder-manager on 2026-12-23. What is left: PR #887 issuecomment-8002774072. In order:
   - advisories F1 and F5 (PR #887 issuecomment-7996060247), advised before owners use the page; they hold no merge. The `getSession()` fault in `choices.js` goes with them (PR #905 issuecomment-8033471594). Planned for `b682-choices`, after `session-dispatch`; Ben's word for that builder is given (2026-12-24). A fix makes a new head, where Green and the review are read again;
   - at the head that merges: `export_static.py --out _site`, and the security review of the page;
   - the merge, from 2027-01-08 (ADR-0026), on Ben's word for that head;
   - then one line to dff-builder-manager: #633 waits on it, and #895 after that.
5. **#663**: held, not dispatched (#663 issuecomment-8004971749). The planner splits it into a database half (etl lane) and a page half (this lane), and asks Ben's go again for the new briefs.
6. **Later, in the planner's order** (#884 issuecomment-7998651855): #868 after #867 and before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February).

### Waiting

- **On Ben:** `session-dispatch`, typed in this manager's chat. His word to resume `a867-team` (PR #905) and `b682-choices` (PR #887) for the fixes is given, by button in this chat on 2026-12-24: "Yes, resume both". It covers the fixes, not a closeout or a merge. No queue entry is raised.
- **On the planner:** the split of #663. One more item was sent to it by message on 2026-12-24, for its private record.

### In flight

- `a867-team` (#867, medium), session `65728772-a014-482a-8c36-3774a4014515`, branch `worktree-a867-team`, clean and pushed at `c12b648`, idle. State-back on #867.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, idle. State-back on #788.
- `b682-choices` (#682, medium) is not in the list of running sessions (2026-12-24); its branch is clean and pushed at `2f7faa9`.
- PR #887: head `2f7faa9`, every check that ran is SUCCESS, no conflict (read 2026-12-24). Gate: 2027-01-08 and Ben's word.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each dispatch: free memory on the PC, floor 7 GB after the start; the script's own floor grows with the project's live builders. Read 2026-12-23 at 19:24Z, after `a867-team` started: 11.3 GB. Then the ticket's text and comments again.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module or a clean environment.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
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
