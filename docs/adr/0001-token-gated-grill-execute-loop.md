# Token-gated grill/execute loop with deferred Phase-0 consolidation

- Status: accepted. **Rewritten 2026-12-30** ([#1140](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1140)): no
  compact is planned any more (the owner, 2026-12-24,
  [tools #405](https://github.com/benjamininja/skills-plugins-hooks-agents/issues/405)), and this record holds no session size. Its
  earlier forms, with the numbers they named, are in the git history.

We run long agentic builds as a repeating loop:
`grill/plan → (Phase 0: consolidate) → save → execute stage → save → … → grill/plan`.
Context quality degrades well before the window fills, so work is cut into
stages and every stage ends with a save. PLAN.md is the durable thread that
survives every save; the cost buckets and stage boundaries on it say where
each save falls.

**When a session saves, and what follows,** stands in the `session-rules`
skill, and for a builder of this repository also in
[GOAL-RUN.md](../../.claude/memory/GOAL-RUN.md), the row Windows. The reason
for the size is in
[ADR-0022 of the tools repository](https://github.com/benjamininja/skills-plugins-hooks-agents/blob/main/docs/adr/0022-save-at-300k.md).

## Key parameters

- **Step cost buckets** (coarse, not exact counts; mid-run token use is
  unmeasurable and false precision is its own waste): `cheap` <2K · `med`
  2–10K · `heavy` 10K+ (whole-notebook JSON read, `/code-review`,
  pipeline-wide scan, a grill-with-docs session).
- **Stage** = the steps we commit to running before one save. Steps are
  grouped into stages, not gated one per save.

## Seam ritual (what we write at each save)

- **PLAN.md = heartbeat**: updated at *every* seam (next stage + buckets +
  boundary markers on plan seams; done/in-progress/blockers on execute seams).
  Cheap, always-on.
- **Memory / ADR / CONTEXT = on real signal only**: consolidation is *deferred
  and batched* into **Phase 0**, which fires at a planning seam only when a
  chunk of work completed since the last consolidation. Hindsight at chunk-end
  beats guessing which lessons are durable per-execute-seam, and it keeps
  execute seams cheap.
- **Phase-0 ordering = plan → consolidate → save**, all in one window: the
  finished chunk's full context is still live, so we plan against it *and*
  write down its durable lessons before the window goes.

## Considered alternatives (rejected)

- **Coast to the context limit, rely on auto-compaction**: lossy, unplanned,
  and quality is already degraded by the time it triggers. The app's automatic
  compact is only a safety net.
- **Exact per-step token estimates**: unmeasurable mid-run, false precision;
  coarse buckets are enough to place a stage boundary.
- **Consolidate inline at every execute seam**: per-seam cost, memory sprawl
  and a worse signal than batched chunk-end hindsight.

## Consequences

- Don't run an execution stage in the same window as a grill session: grill
  loads docs and carries the grill/caveman skill definitions, dead weight
  during execution.
- CLAUDE.md carries the one-line pointer to this discipline; PLAN.md carries
  the live buckets/stages/⟂ markers.
