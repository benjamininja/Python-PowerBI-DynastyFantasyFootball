# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-23, session `ce2d1240-0e3a-48d2-85da-425fc7026c3c`, the lane's first; no clear and no compact yet.

### Next (in order)

1. **#413** is with builder `e413-draftsharks`, its second session (In flight). The planner's rulings on the three open readings (#413 issuecomment-8004970911) were sent to it 2026-12-23. At its Green, check them in the diff (no rank filled from row order; crosswalk rows of unlisted players kept; the error names each failed board), then: one `pr-code-reviewer` with `mrp-dff-code-review`, then the merge. `builder-state/probe.py` is already read and in its limits (same comment). The PR changes `docs/sources.yml` and `docs/site/stages.yml`, outside the closed list, so it needs Ben's word.
2. **#558 brief 4** is with builder `e558-season2` (In flight). At its Green: re-prove, code review, then the merge. A tests-only PR may merge when Green; a changed step merges from 2027-01-08.
3. **#590** (medium, `Profile: research`, `venv: no`) and **#826** (medium, `venv: light`): Ben's go is on each ticket (#590 issuecomment-8004638313, #826 issuecomment-8004639298). Each starts after #558 brief 4, above the 7 GB floor, two builders at once at most. #826's PR gets the planner's read and Ben's merge word. **#857** still needs Ben's go, asked after #558 brief 4 and #413.
4. **`scripts/run_pipeline.py`, one builder at a time:** #413, then #879 (no `--write` of the hand load before it merges), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
5. **#558 brief 2** (medium; may start now, changes `02d`) when a builder slot and memory allow; merges from 2027-01-08. **Brief 3** (low) after #879.
6. **#559, then #553:** the planner puts their header lines in form and brings them to Ben.
7. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** nothing.
- **On the planner:** the routing rule between the etl and app lanes, on #884. Until it is settled: before a dispatch that changes files in the app lane's folders, or a published table the bot, trade-bud or Power BI reads, beyond what its brief names, send the planner one line (planner's message, 2026-12-23).
- **On a free builder slot and memory:** #590, #826, then #558 brief 2 (items 3 and 5).
- **Behind other tickets:** #789 and #790 (after #788), #484 (after #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e413-draftsharks` (#413, medium, no profile: the probe is finished), session `84c4995a-2a93-45c0-af47-5591e8ce34b7`, on its first session's branch at `39b7cc0`. The first session, `ee208323-1d89-487f-a1f3-b842fa82a630`, reached its context limit and was stopped 2026-12-23. No PR yet.
- `e558-season2` (#558 brief 4, low, no profile), session `a955cbf8-5c00-4dbe-92c7-f05f6801c6f1`, base `67099ae`, dispatched 2026-12-23. No PR yet.

### Peers

dff-planner, dff-builder-manager, dff-app-manager, tools-builder-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- After #413 merges: the counts of the first live Close Day per board, format and position group, posted on #413.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).

### Decided since the last merged state PR

- 2026-12-23: Ben invoked `session-dispatch` in this session. #413 dispatched before #558 brief 4, since memory allowed one start and #413 holds up three tickets (#413 issuecomment-8004353940).
- 2026-12-23: Ben's go for #590 and #826, by button (item 3).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor is lower (4,096 MB plus steps), so the manager checks the 7 GB by hand. One builder holds about 450 MB, read 2026-12-23.
