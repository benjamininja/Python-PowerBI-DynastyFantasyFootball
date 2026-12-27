# Memory index: Python-PowerBI-DynastyFantasyFootball

One line per file. Nothing else is written here: a decision goes in an ADR, a
finding on its ticket, state in a role's own state file. Cross-project memory is
the owner's (`C:\Users\benha\.claude\memory\`).

## The project's own notes, in `docs/reference/`

A PR that changes what a note describes corrects the note (#633).

- [data-model.md](../../docs/reference/data-model.md): the star schema, each table's grain, the identity model, the dynasty EAV fact, the pipelines
- [powerbi-semantic-model.md](../../docs/reference/powerbi-semantic-model.md): the PBIP model's names, the rename cascade, Prep-for-AI gates, the dynasty measures
- [project-fantasy-football.md](../../docs/reference/project-fantasy-football.md): league context, contract types, the notebook inventory, source registries, Supabase access
- [mouserat-trade-bud.md](../../docs/reference/mouserat-trade-bud.md): the trade tool as it is today
- [trade-bud-valuation.md](../../docs/reference/trade-bud-valuation.md): how a player and a pick get a value (ADR-0013)
- [fantrax-players-grid.md](../../docs/reference/fantrax-players-grid.md): Fantrax's `getPlayerStats` grid and how it was captured
- [startup-draft-board-05a.md](../../docs/reference/startup-draft-board-05a.md): the startup draft board script

## The sessions' files, in this folder

- [GOAL-RUN.md](GOAL-RUN.md): this project's own rules, the lanes and the stages
- [GOAL-RUN-MERGE.md](GOAL-RUN-MERGE.md): the CI checks, what merges on Green, state saves; read right before a merge or a save
- [schema-change-checks.md](schema-change-checks.md): the order of migrations, and the check after a schema change lands
- `PLANNER.md`, on the branch `state/dff-planner`: the planner's state
- `ETL-MANAGER.md`, `APP-MANAGER.md` and `DOCS-MANAGER.md`, each on its branch `state/dff-<lane>-manager`: the lane managers' state
- `NEEDS-OWNER.md`: what waits on the owner; a local file in the main checkout, kept out of git

## Elsewhere

- [GLOSSARY.md](../../GLOSSARY.md): the domain's words
- [docs/adr/](../../docs/adr/): the decisions, one file each
- [docs/SOURCES.md](../../docs/SOURCES.md): the outside sources, made from `docs/sources.yml` (ADR-0007)
- [PLAN.md](../../PLAN.md): the plan of record
