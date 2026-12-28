# Component publication starts with the KiCad audit

1. Confirm an exact manufacturer, full ordering code, footprint and fitted
   pin mapping. Preserve reviewed PDF hashes and physical page locators in
   `components/sources.json` and decisions and unknowns in
   `components/review-notes.json`. Preserve every historical package.
2. Run `scripts/components.py --write` and `--check` with KiCad 10's Python.
   Inspect the generated owner records under `.claude/skills/` and the
   difference in `components/placements.json`. Confirm the 16 purchasing
   lines and 59 placements, plus 16 non-orderable features, or justify a
   changed inventory in review.
3. Review the publication selection, matrix, assets, function aliases in
   `circuit/scripts/evidence.py` and any cross-component rules. The adapter writes a
   disposable manual inventory under `.circuit-cache/bundles/`, with
   `generator_specs: []`. Never edit the cache. The preserved v1 contract
   lives in [the audit reference](component-spec-audit/references/contract.md).
4. Run `pnpm circuit:generate`. Inspect which claims and uncertainties appear
   in the generated record, pin tables, catalog and integration pages. Review
   the fitted pin diagrams and viewer separately from the package renderer.
   Run the [host checks](../doc/CLAUDE.md) and commit generated content and
   preflight with the reviewed data. Never infer physical acceptance from a
   generated page, source match, model or rule.
