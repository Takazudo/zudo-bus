# Editing the zudo-bus site

Write English Markdown or MDX in `doc/src/content/docs/`. Give every document
a frontmatter `title`, `description` and numeric `sidebar_position`. Use
`index.mdx` for category landings. `doc/zfb.config.ts` owns the header and
`doc/src/sidebars.ts` gives each category its own sidebar. Link between pages
with relative `.md`/`.mdx` paths and use `/orders/...` for public downloads.
Before adding or moving a page, or changing what a page is for, read
[AUTHORING.md](AUTHORING.md). Four pages in `verification/` are copied into
order packages and have their own link rule there.
The default theme is used without overriding the theme pack. The artifact is
served at the domain root with Workers Static Assets.

## Keep records reproducible

Run commands at the repository root with Node 26.15.1, pnpm 11.5.2, Python 3.12+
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
assembly page to inspect placement. Neither view validates physical fit.
That page shows `<ModelStage>` with two generated files in `doc/public/models/`.
Read `project/bus-preview/README.md` before changing the model or its links.

## Verify before pushing

Run `pnpm circuit:doctor`, `pnpm circuit:check`, `pnpm check` before generation
to detect drift, then `pnpm previews:3d:check`, `GEN_DOC_HISTORY=1 pnpm build`
and `pnpm check:site`. Use a full-history checkout for history builds. Run
`pnpm test:site:browser` and `pnpm test:bus-preview:browser` with Playwright
Chromium installed. Both serve the built tree at the domain root, so build first. Use `pnpm dev` for editing.
If the board changes, refresh the silkscreen artwork with KiCad's Python and
`project/bus-preview/silkscreen.py`. If a board or model changes, regenerate with
`pnpm previews:3d:generate`, review registration and update the screenshots before accepting the change.

Production deploy uses the main-only GitHub environment `zudo-bus-docs-production`.
Its deploy credential has Editor scope for `zudo-bus` only. Domain attachment
is a separately managed Cloudflare Worker setting; the deployment does not
manage DNS or custom domains.
