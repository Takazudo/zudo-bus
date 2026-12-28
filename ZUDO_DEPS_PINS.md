# zudo-bus documentation dependency pins

Reviewed 2026-12-28. Node 26 LTS (>=26.15.0) and pnpm 11.5.2 use one root `pnpm-lock.yaml`.
The retired Docusaurus workspace and nested formatter had no registry pins
under the first-party scope. The old formatter lock and documentation-only
lock were retired with their manifests. The new workspace uses Prettier in
both packages, including the KiCad BOM formatter.

## Tracked sources

| Repository and channel | Immutable commit | Upstream paths | Local paths and differences |
| --- | --- | --- | --- |
| Takazudo/zudo-circuit-doc main (scaffold after create-zudo-circuit-doc 0.2.4) | 1a1fa15921cb7e6af1da392a58ef82775b356af1 | packages/create-zudo-circuit-doc/templates/default | Root and doc manifests, pnpm-workspace.yaml, circuit.config.ts, circuit/, doc/pages, doc/scripts/check-links.js, doc/src/styles, doc/src/chrome-bindings.tsx, doc/public favicons, doc/tsconfig.json, doc/zfb.config.ts. Default Graphite theme, manual generated input, `agentResources: false`, `docSources: []`, CAD disabled, Cloudflare root route, fitted pad links. The docs route stub, index route, link checker, global CSS and tsconfig equal the scaffold. |
| Takazudo/zudo-circuit-doc stable ^0.7.1 | 4cb5b10f52c7e0193257555858471ba8792bb5a7 | packages/circuit-doc | Both manifests and root lock. Asynchronous route, MDX extras and runtime-owned projection. |
| Takazudo/zudo-front-builder stable 10.2.0 | 7987a0f144005cfa8093beb65595a8c2c8fb489c | packages/zfb, packages/zfb-runtime, crates/zfb-md-wasm/npm | Exact host pins and root lock. Keep compiler, runtime and WASM together. |
| zudolab/zudo-doc stable 19.3.1 | 6f88e7ef8561109a99a3a8340de627f79868f8ed | packages/zudo-doc, packages/doc-history-server | Exact 19.3.1 pins and root lock. History bindings retained. |
| Takazudo/zudo-pd main | 01356b8397dfa374002388df7883791248eb1f6c | circuit/publication/matrix.json, doc/.htmlvalidate.json, doc/zfb.config.ts, circuit/scripts/site-navigation-browser-smoke.mjs | Publication matrix, HTML gate, theme settings and scripts/test-site-browser.mjs adapted for one project, production prefix, Netlify and Playwright. |
| Takazudo/zudo-pd main | 01356b8397dfa374002388df7883791248eb1f6c | project/pd-preview/{kicad_pcb.py,extract.py,test_extract.py} | project/bus-preview counterparts. Full single board and contained model conversion. The page and viewer of zudo-pd are no longer used. |
| Takazudo/zudo-circuit-doc stable @takazudo/zudo-model-stage 0.2.0 | ec9428c098cab1de95528d719067da0cbe545c07 | packages/model-stage | Viewer of the assembly page. Both manifests: the model build validates the stage definition, and the part links use `encodeState`. `three` in the root manifest must equal the exact version that this package pins (0.187.0). |

## Update procedure

1. Resolve registry channels across both manifests in dry-run mode. Preserve
   pins and operators. Verify GitHub commit IDs or dereferenced release tags,
   inspect changelogs and run npm tarball diffs before changing the lock.
2. Generate a separate empty scaffold with
   `npm exec --package=create-zudo-circuit-doc@0.2.4 -- create-zudo-circuit-doc <empty-dir> --name zudo-bus --title zudo-bus --agent none --no-git --no-install --yes`.
   Manually compare the paths above. Keep the original evidence audit, all
   historical downloads, the site prefix and the project-specific bindings.
   Compare the extraction sources separately and recheck model licensing.
   After a viewer update, match `three`, rebuild the model and run its browser test.
3. Update pins together and install with strict peers. Check a fresh frozen
   install, run the gates in doc/CLAUDE.md and inspect the rendered output at
   mobile and desktop widths. Record the newly verified commit and review date.

## Compatibility decision

zudo-circuit-doc 0.7.1 peers on zudo-doc ^19.3.1 and ZFB ^10.2.0 and needs
Node 26.15.0 or newer, so the site moved to one family: zudo-doc and history
server 19.3.1, and ZFB, runtime and md-wasm 10.2.0. These were the newest
published versions on the review date. Skipped families: circuit 0.6 with
zudo-doc 19.1.1 / ZFB 10.0.1, and zudo-doc 16 to 18.

Two host changes came with it. Runtime 0.7 needs the evidence marker of every
integration rule, so the `rule-` special case in `EvidenceAnchor` was removed.
The generated component pages say "Declared fit" and mark manual placements
as unverified. The doc-host manifest admits `diff` 10 and `@types/node` 26,
as the scaffold does.

CI installs Node 26.15.1. `workerd` stays unbuilt, because static publishing
does not start it.
