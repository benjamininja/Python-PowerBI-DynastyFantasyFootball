# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-23, session `ce2d1240-0e3a-48d2-85da-425fc7026c3c`, the lane's first; no clear and no compact yet.

### Next (in order)

1. **#413** is with builder `e413-draftsharks` (In flight). At its Green: read its `builder-state/probe.py` against www.draftsharks.com, one `pr-code-reviewer` with `mrp-dff-code-review`, then the merge. The PR changes `docs/sources.yml` and `docs/site/stages.yml`, outside the closed list, so it needs Ben's word.
2. **#558 brief 4** (low; Ben's go, #558 issuecomment-7997771251): the brief is ready and its dry run passed; held on memory only. Dispatch as `e558-season2` when about 7,500 MB or more is free, or when a builder closes. Post the lane line on #558 first. A tests-only PR may merge when Green; a changed step merges from 2027-01-08.
3. **Ask Ben by button** for a go on #590 (research) and #826 (changes `migrate.yml`). #857 comes later, after #558 brief 4 and #413.
4. **`scripts/run_pipeline.py`, one builder at a time:** #413, then #879 (no `--write` of the hand load before it merges), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
5. **#558 brief 2** (medium; may start now, changes `02d`) when a builder slot and memory allow; merges from 2027-01-08. **Brief 3** (low) after #879.
6. **#559, then #553:** the planner puts their header lines in form and brings them to Ben.
7. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** the go on #590 and #826 (item 3).
- **On memory:** #558 brief 4 (item 2).
- **Behind other tickets:** #789 and #790 (after #788), #484 (after #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e413-draftsharks` (#413, medium, `Profile: probe`), session `ee208323-1d89-487f-a1f3-b842fa82a630`, base `67099ae`, dispatched 2026-12-23. No PR yet.

### Peers

dff-planner, dff-builder-manager, dff-app-manager, tools-builder-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- After #413 merges: the counts of the first live Close Day per board, format and position group, posted on #413.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).

### Decided since the last merged state PR

- 2026-12-23: Ben invoked `session-dispatch` in this session. #413 dispatched before #558 brief 4, since memory allowed one start and #413 holds up three tickets (#413 issuecomment-8004353940).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor is lower (4,096 MB plus steps), so the manager checks the 7 GB by hand. One builder holds about 450 MB, read 2026-12-23.
