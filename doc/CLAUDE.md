# Editing the zudo-bus site

Write English Markdown or MDX in `doc/src/content/docs/`. Give every document
a frontmatter title and, when needed, a numeric `sidebar_position`. Use
`index.mdx` for category landings. The Sumi host in `doc/zfb.config.ts`
owns header navigation. Add new top-level categories there. Use
`/docs/overview/` for site routes and `/orders/...` for public downloads.
ZFB applies `/pj/zudo-bus/` once. Explicit JSX bindings must include the
prefix themselves. Netlify serves the flat `doc/dist` tree via `_redirects`.

## Keep records reproducible

Run commands at the repository root with Node 24, pnpm 11.5.2, Python 3.12+
and KiCad 10. Start with `pnpm install --frozen-lockfile --strict-peer-dependencies`.
Use KiCad's Python for `scripts/components.py --write` after reviewing parts,
then run `pnpm circuit:generate`. Commit generated pages under
`doc/src/content/docs/components/` and `circuit/generated/preflight.json`.
Never hand-edit them. The KiCad audit still owns the BOM and checks the actual
design. Manual inventory validation alone cannot bind a schematic or PCB.

`circuit/scripts/evidence.py` projects reviewed records into the runtime's
manual provider in the ignored `.circuit-cache/`. The publication selection,
field matrix and assets in `circuit/publication/` are explicit allowlists.
Keep raw skills, internal notes and PDF copies out of public assets. Review
`circuit/circuit-spec-integration/references/rules.json` for cross-part rules.
Manufacturer mirrors retain their SHA-256 and reviewed page locators. Their
claims do not acquire a primary-source PASS from the migration. The pad
diagrams in `src/chrome-bindings.tsx` show actual fitted pad centers. Use the
assembly viewer to inspect placement. Neither view validates physical fit.

## Verify before pushing

Run `pnpm circuit:doctor`, `pnpm circuit:check`, `pnpm check` before generation
to detect drift, then `pnpm previews:3d:check`, `GEN_DOC_HISTORY=1 pnpm build`
and `pnpm check:site`. Use a full-history checkout for history builds. Run
`pnpm test:site:browser` and `pnpm test:bus-preview:browser` with Playwright
Chromium installed. The site test serves the actual Netlify mount. The stock
ZFB preview server does not reproduce this rewrite. Use `pnpm dev` for editing.
If a board or model changes, regenerate with `pnpm previews:3d:generate`,
review registration and update the screenshots before accepting the change.
