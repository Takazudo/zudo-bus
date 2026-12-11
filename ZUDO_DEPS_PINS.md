# zudo-bus documentation dependency pins

Reviewed 2026-12-11. Node 24 and pnpm 11.5.2 use one root `pnpm-lock.yaml`.
The retired Docusaurus workspace and nested formatter had no registry pins
under the first-party scope. The old formatter lock and documentation-only
lock were retired with their manifests. The new workspace uses Prettier in
both packages, including the KiCad BOM formatter.

## Tracked sources

| Repository and channel | Immutable commit | Upstream paths | Local paths and differences |
| --- | --- | --- | --- |
| Takazudo/zudo-circuit-doc stable create-zudo-circuit-doc 0.2.4 | 42e01403f69c5552bd71707a7635edbfc495b4ae | packages/create-zudo-circuit-doc/templates/default | Root and doc manifests, pnpm-workspace.yaml, circuit.config.ts, circuit/, doc/pages, doc/scripts/check-links.js, doc/src/styles, doc/src/chrome-bindings.tsx, doc/public favicons, doc/tsconfig.json, doc/zfb.config.ts. Sumi, manual generated input, no raw skills, Netlify subpath, fitted pad links. |
| Takazudo/zudo-circuit-doc stable ^0.5.0 | d687680aa31b9be7a9cb7e99e1a9265e24fe13de | packages/circuit-doc | Both manifests and root lock. Asynchronous route, MDX extras and runtime-owned projection. |
| Takazudo/zudo-front-builder stable 8.3.1 | d1abffada1026b880037a33cb5fe664a67a83558 | packages/zfb, packages/zfb-runtime, crates/zfb-md-wasm/npm | Exact host pins and root lock. Keep compiler, runtime and WASM together. |
| zudolab/zudo-doc stable 15.x | f7d47ad06eec04f792d45501be843d99f1949d16 | packages/zudo-doc, packages/doc-history-server | Exact 15.0.3 pins and root lock. Sumi and history bindings retained. |
| Takazudo/zudo-pd main | 01356b8397dfa374002388df7883791248eb1f6c | circuit/publication/matrix.json, doc/.htmlvalidate.json, doc/zfb.config.ts, circuit/scripts/site-navigation-browser-smoke.mjs | Publication matrix, HTML gate, theme settings and scripts/test-site-browser.mjs adapted for one project, production prefix, Netlify and Playwright. |
| Takazudo/zudo-pd main | 01356b8397dfa374002388df7883791248eb1f6c | project/pd-preview/{kicad_pcb.py,extract.py,shell.html,viewer.js,build.mjs,test_extract.py,test_browser.mjs} | project/bus-preview counterparts. Full single board, contained model conversion and right-edge protective cover. |

## Update procedure

1. Resolve registry channels across both manifests in dry-run mode. Preserve
   pins and operators. Verify GitHub commit IDs or dereferenced release tags,
   inspect changelogs and run npm tarball diffs before changing the lock.
2. Generate a separate empty scaffold with
   `npm exec --package=create-zudo-circuit-doc@0.2.4 -- create-zudo-circuit-doc <empty-dir> --name zudo-bus --title zudo-bus --agent none --no-git --no-install --yes`.
   Manually compare the paths above. Keep the original evidence audit, all
   historical downloads, the site prefix and the project-specific bindings.
   Compare the viewer sources separately and recheck model licensing.
3. Update pins together and install with strict peers. Check a fresh frozen
   install, run the gates in doc/CLAUDE.md and inspect the rendered output at
   mobile and desktop widths. Record the newly verified commit and review date.

## Compatibility decision

The resolver proposed zudo-doc and history 16.0.1. That family requires
Node 26.13.1 or newer for zudo-doc. Circuit 0.5.0 requires Node 24 and
zudo-doc ^15.0.1, so the newest mutually supported pair is 15.0.3.
The published 15.0.1 to 15.0.3 diff updates the subpath search and history
plugins, route context and ZFB peer floor. No theme stylesheet changed.
The history package changed metadata and changelog only. The ZFB 8.1.2
to 8.3.1 diff updates the native CLI, lockstep peer and WASM binaries,
with no removed host export found. Stable scaffold pins produced no
prerelease graduation or stale-tag warnings.
