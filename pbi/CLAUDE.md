# `pbi/` — Power BI / TMDL standards

PBIP project at `pbi/mouserat2/` (TMDL semantic model + PBIR report),
git-tracked source-control format — edit in place, user reviews the diff
(not a live Fabric model). Legacy `pbi/Mouserat2.pbix` is separate/untracked
in commits unless asked.

- **Naming**: tables `Fact_`/`Dim_` PascalCase; columns PascalCase. True
  initialisms UPPERCASE (NFL, ADP, GSIS, ID, UID); non-initialism shorthand is
  Title-case (`Ovr`, not `OVR`). **`sourceColumn` stays snake_case** — it maps
  to the parquet column; Power Query M is untouched. Relationships:
  `{FromTable}_to_{ToTable}_via_{Key}`.
- **Rename cascade**: a column/table rename touches table decl +
  `partition`/`sortByColumn`, DAX `Table[col]` refs, `relationships.tmdl`
  (`fromColumn`/`toColumn` + relationship names), `cultures/en-US.tmdl`
  (`ConceptualEntity`/`ConceptualProperty` + `"Table.col"` keys), and the
  report (`Entity`/`Property`/`nativeQueryRef`/`queryRef`). Build the
  `sourceColumn`→decl map first; never touch `File.Contents(...parquet)`
  paths or PQ source-column refs. Then check that each DAX, relationship and
  report reference still resolves: `tests/test_pbi_measure_refs.py` covers
  measures only.
- **Prep-for-AI gates**: every visible table/column/measure gets `///`
  description (≤200 chars, no filler) + matching `Synonyms` /
  `SynonymCollection` annotations (3–7 terms, identical in both). Hidden
  objects get `///` only, no synonyms. Never add phantom annotations
  (`Copilot_*`, `FDA_*`, `AI_*`) not already present.
- **Fidelity**: preserve `lineageTag`/`sourceLineageTag` verbatim and all
  non-AI annotations (`SummarizationSetBy`, `PBI_FormatHint`,
  `changedProperty`, `sortByColumn`) on every edit.
- **Power BI Desktop may be open and autosaving**: unrelated `pbi/` churn
  (`en-US.tmdl`, `visual.json`, `diagramLayout.json`, `Dim_*.tmdl`) can appear
  mid-session. Never `git add -A`; check `git diff --cached --stat` is
  feature-only before a commit. Before trusting an earlier read of a TMDL
  file, check its mtime (`ls -la --time-style=full-iso <file>`); if it changed
  without an edit of yours, stop and ask whether Desktop is open.
- **Dynasty model (post 2026-06-12)**: `fact_dynasty_ranking_metrics` is the
  only dynasty fact, with its own `GSISID` → `Dim_NFLPlayers` relationship.
  `MetricNum` and rank columns default `summarizeBy: average` (sums of ranks
  are meaningless). Source attribution lives on `Dim_DynastyMetric.SourceName`
  (one source per `MetricKey`), not on the fact.
- **Measures**: dynasty `_Measures` use latest-snapshot + average-across-format,
  filtered on the stable `MetricKey` (not the user-editable `MetricLabel`).
  `(total)` subtotal-correct variants live in `Dynasty Rankings - extra`. Raw
  `MetricNum` for trend visuals (latest-snapshot measures collapse history).
