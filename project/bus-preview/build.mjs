import { build } from "esbuild";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";

const here = import.meta.dirname;
const root = path.resolve(here, "../..");
const output = path.join(root, "doc/public/assets/bus-preview/bus-3d.html");
const read = (filename) => readFileSync(path.join(here, filename), "utf8");
const data = execFileSync("python3", [path.join(here, "extract.py")], {
  maxBuffer: 24e6,
  encoding: "utf8",
}).trim();
const js = await build({
  entryPoints: [path.join(here, "viewer.js")],
  bundle: true,
  format: "iife",
  platform: "browser",
  target: "es2022",
  minify: true,
  legalComments: "inline",
  write: false,
});
const substitutions = {
  APP: js.outputFiles[0].text,
  DATA: data.replaceAll("<", "\\u003c"),
  LICENSES: [
    "Adapted from Takazudo/zudo-pd project/pd-preview at 01356b8397dfa374002388df7883791248eb1f6c and Takazudo/zudo-osc-hole-field.",
    "Project WRL and cover from Takazudo/zudo-bus.",
    "Stock package meshes tessellated from KiCad 10.0.0, © KiCad, CC BY-SA 4.0 with design exception. https://gitlab.com/kicad/libraries/kicad-packages3D/-/blob/10.0.0/LICENSE.md",
    "Three.js and OrbitControls " +
      JSON.parse(read("../../node_modules/three/package.json")).version,
    read("../../node_modules/three/LICENSE"),
  ].join("\n\n"),
};
if (/<\/script|<!--/i.test(substitutions.APP))
  throw new Error("Unsafe script delimiter");
const html = read("shell.html").replace(
  /@@(APP|DATA|LICENSES)@@/g,
  (_, name) => substitutions[name],
);
if (Buffer.byteLength(html) > 24000000)
  throw new Error("Preview exceeds 24 MB");
if (process.argv.includes("--check")) {
  if (readFileSync(output, "utf8") !== html)
    throw new Error("Stale preview. Run pnpm previews:3d:generate.");
} else {
  mkdirSync(path.dirname(output), { recursive: true });
  writeFileSync(output, html);
}
console.log(path.relative(root, output), Buffer.byteLength(html), "bytes");
