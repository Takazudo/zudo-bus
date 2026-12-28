import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { parseStageDefinition } from "@takazudo/zudo-model-stage";
import ClipperLib from "clipper-lib";
import * as THREE from "three";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";
import {
  mergeVertices,
  toCreasedNormals,
} from "three/addons/utils/BufferGeometryUtils.js";

const here = import.meta.dirname;
const root = path.resolve(here, "../..");
const models = path.join(root, "doc/public/models");
// Cloudflare Workers Static Assets refuses a file above 25 MiB.
const SIZE_LIMIT = 20e6;

const data = JSON.parse(
  execFileSync("python3", [path.join(here, "extract.py")], {
    maxBuffer: 64e6,
    encoding: "utf8",
  }),
);

// Millimetres above the board face. This is an order for drawing, not a real thickness.
const COPPER_OFFSET = 0.035;
const SILKSCREEN_OFFSET = 0.055;
const COLORS = { mask: 0x0d3b2c, copper: 0x7d5a24, silkscreen: 0xf7f8f3 };

// ── Flat shapes, in integer micrometres and KiCad's Y-down coordinates ──────

const UNITS_PER_MM = 1000;
const { Clipper, ClipType, PolyFillType, PolyTree, PolyType, JS } = ClipperLib;
const { degToRad } = THREE.MathUtils;

const point = (x, y) => ({
  X: Math.round(x * UNITS_PER_MM),
  Y: Math.round(y * UNITS_PER_MM),
});
const ring = (points) => {
  const out = points.map(([x, y]) => point(x, y));
  // Every input winds the same way, so that overlapping copper adds up.
  if (!Clipper.Orientation(out)) out.reverse();
  return out;
};

/** Points of a local outline, turned by KiCad's angle and moved into place. */
function place(points, x, y, angle) {
  const cos = Math.cos(degToRad(-angle));
  const sin = Math.sin(degToRad(-angle));
  return points.map(([u, v]) => [x + u * cos - v * sin, y + u * sin + v * cos]);
}

function roundedRect(width, height, radius, steps = 8) {
  const points = [];
  const corners = [
    [1, 1],
    [-1, 1],
    [-1, -1],
    [1, -1],
  ];
  for (const [quarter, [sx, sy]] of corners.entries())
    for (let i = 0; i <= (radius > 0 ? steps : 0); i++) {
      const turn = ((quarter + i / steps) * Math.PI) / 2;
      points.push([
        sx * (width / 2 - radius) + radius * Math.cos(turn),
        sy * (height / 2 - radius) + radius * Math.sin(turn),
      ]);
    }
  return points;
}

const oval = (x, y, width, height, angle) =>
  ring(
    place(roundedRect(width, height, Math.min(width, height) / 2), x, y, angle),
  );

const line = ([x1, y1, x2, y2, width]) =>
  oval(
    (x1 + x2) / 2,
    (y1 + y2) / 2,
    Math.hypot(x2 - x1, y2 - y1) + width,
    width,
    -THREE.MathUtils.radToDeg(Math.atan2(y2 - y1, x2 - x1)),
  );

function pad([x, y, width, height, angle, shape, ratio, polygon]) {
  if (shape === "circle" || shape === "oval")
    return [oval(x, y, width, height, angle)];
  const radius = shape === "roundrect" ? Math.min(width, height) * ratio : 0;
  const outlines = [roundedRect(width, height, radius)];
  if (polygon.length > 0) outlines.push(polygon);
  return outlines.map((outline) => ring(place(outline, x, y, angle)));
}

function combine(type, subject, clip = []) {
  const clipper = new Clipper();
  clipper.AddPaths(subject, PolyType.ptSubject, true);
  if (clip.length > 0) clipper.AddPaths(clip, PolyType.ptClip, true);
  const tree = new PolyTree();
  const fill = PolyFillType.pftNonZero;
  if (!clipper.Execute(type, tree, fill, fill))
    throw new Error("Polygon clipping failed");
  return tree;
}

const paths = (tree) => Clipper.PolyTreeToPaths(tree);

/** three.js shapes with holes, with Y up. */
const shapesOf = (outlines) =>
  outlines.map(([outer, ...holes]) => {
    const vectors = (points) =>
      points.map(
        ({ X, Y }) => new THREE.Vector2(X / UNITS_PER_MM, -Y / UNITS_PER_MM),
      );
    const shape = new THREE.Shape(vectors(outer));
    shape.holes = holes.map((hole) => new THREE.Path(vectors(hole)));
    return shape;
  });

const treeShapes = (tree) =>
  shapesOf(
    JS.PolyTreeToExPolygons(tree).map(({ outer, holes }) => [outer, ...holes]),
  );

// ── Meshes ──────────────────────────────────────────────────────────────────

/** Smooth across rounded faces, sharp at corners, with every vertex stored once. */
function solid(geometry) {
  geometry.deleteAttribute("uv");
  return mergeVertices(toCreasedNormals(geometry, degToRad(35)), 1e-4);
}

/** A flat face without normals: the viewer computes them, and the file stays small. */
function face(shapes, z, facesDown) {
  const geometry = new THREE.ShapeGeometry(shapes).translate(0, 0, z);
  geometry.deleteAttribute("uv");
  geometry.deleteAttribute("normal");
  const { array } = geometry.index;
  if (facesDown)
    for (let i = 0; i < array.length; i += 3)
      [array[i], array[i + 1]] = [array[i + 1], array[i]];
  return geometry;
}

const material = (name, color, roughness, metalness = 0) =>
  new THREE.MeshStandardMaterial({ name, color, roughness, metalness });

const { thickness } = data;
const outline = ring(data.outline);
const openings = [
  ...data.holes.map((hole) => oval(...hole)),
  ...data.cutouts.map(ring),
];
const boardArea = combine(ClipType.ctDifference, [outline], openings);
const boardShapes = treeShapes(boardArea);
if (boardShapes.length !== 1) throw new Error("The board must be one solid");

const scene = new THREE.Group();
scene.name = "zudo-bus";
// Provenance travels inside the file; the viewer does not show it.
scene.userData = {
  revision: data.revision,
  inputs: data.inputs,
  licenses: [
    "Board and project package models: Takazudo/zudo-bus",
    "Stock package meshes tessellated from KiCad 10.0.0, © KiCad, CC BY-SA 4.0 with design exception. https://gitlab.com/kicad/libraries/kicad-packages3D/-/blob/10.0.0/LICENSE.md",
  ],
};
scene.scale.setScalar(0.001); // glTF is in metres.

function group(name) {
  const node = new THREE.Group();
  node.name = name;
  scene.add(node);
  return node;
}

function addMesh(parent, name, geometry, surface) {
  const mesh = new THREE.Mesh(geometry, surface);
  mesh.name = name;
  parent.add(mesh);
  return mesh;
}

addMesh(
  group("board"),
  "board~substrate",
  solid(
    new THREE.ExtrudeGeometry(boardShapes, {
      depth: thickness,
      bevelEnabled: false,
    }).translate(0, 0, -thickness),
  ),
  material("solder mask", COLORS.mask, 0.55),
);

const copperSurface = material("copper", COLORS.copper, 0.6, 0.15);
const silkscreenSurface = material("silkscreen", COLORS.silkscreen, 0.8);
const sides = [
  { copper: "F.Cu", ink: "F.SilkS", name: "front", z: (gap) => gap },
  {
    copper: "B.Cu",
    ink: "B.SilkS",
    name: "back",
    z: (gap) => -thickness - gap,
  },
];
for (const { copper, ink, name, z } of sides) {
  const isBack = name === "back";
  const source = data.copper.find((entry) => entry.layer === copper);
  const conductors = combine(ClipType.ctUnion, [
    ...source.polygons.map(ring),
    ...source.lines.map(line),
    ...source.pads.flatMap(pad),
    ...source.vias.map(([x, y, size]) => oval(x, y, size, size, 0)),
  ]);
  const copperArea = combine(
    ClipType.ctIntersection,
    paths(conductors),
    paths(boardArea),
  );
  addMesh(
    group(`${name}-copper`),
    `${name}-copper~artwork`,
    face(treeShapes(copperArea), z(COPPER_OFFSET), isBack),
    copperSurface,
  );
  const { shapes } = data.silkscreen.find((entry) => entry.layer === ink);
  const inked = shapes.map((rings) =>
    rings.map((values) =>
      Array.from({ length: values.length / 2 }, (_, i) =>
        point(values[i * 2], values[i * 2 + 1]),
      ),
    ),
  );
  addMesh(
    group(`${name}-silkscreen`),
    `${name}-silkscreen~artwork`,
    face(shapesOf(inked), z(SILKSCREEN_OFFSET), isBack),
    silkscreenSurface,
  );
}

// ── Components ──────────────────────────────────────────────────────────────

const bodySurfaces = new Map();
function bodySurface(color) {
  const key = color.join();
  if (!bodySurfaces.has(key)) {
    const tone = new THREE.Color().setRGB(...color, THREE.SRGBColorSpace);
    bodySurfaces.set(key, material(`body ${tone.getHexString()}`, tone, 0.6));
  }
  return bodySurfaces.get(key);
}

/** One geometry per colour, shared by every placement of the package. */
function packageMeshes(sources) {
  const byColor = new Map();
  for (const { points, faces, color } of sources) {
    const key = color.join();
    if (!byColor.has(key)) byColor.set(key, { color, corners: [] });
    const { corners } = byColor.get(key);
    for (let i = 0; i < faces.length; i += 3) {
      const triangle = faces.slice(i, i + 3).map((index) => points[index]);
      // A triangle without area has no normal.
      const [a, b, c] = triangle.map((xyz) => new THREE.Vector3(...xyz));
      if (new THREE.Triangle(a, b, c).getArea() > 1e-9)
        corners.push(...triangle.flat());
    }
  }
  return [...byColor.values()].map(({ color, corners }) => {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute(
      "position",
      new THREE.Float32BufferAttribute(corners, 3),
    );
    return { geometry: solid(geometry), surface: bodySurface(color) };
  });
}

const packages = Object.fromEntries(
  Object.entries(data.models).map(([name, sources]) => [
    name,
    packageMeshes(sources),
  ]),
);
const components = group("components");
for (const part of data.parts) {
  const turn = (degrees) =>
    new THREE.Matrix4().makeRotationZ(degToRad(degrees));
  const transform = new THREE.Matrix4()
    .makeTranslation(part.x, -part.y, 0)
    .multiply(turn(part.rotation))
    .multiply(new THREE.Matrix4().makeTranslation(...part.offset))
    .multiply(turn(part.modelRotation));
  for (const [i, { geometry, surface }] of packages[part.name].entries()) {
    const mesh = addMesh(components, `${part.ref}~${i}`, geometry, surface);
    transform.decompose(mesh.position, mesh.quaternion, mesh.scale);
  }
}

// ── Stage definition ────────────────────────────────────────────────────────

const definition = {
  version: 1,
  title: `zudo-bus ${data.revision}`,
  sources: [{ id: "bus", url: "zudo-bus.glb" }],
  partPattern: "^([^~]+)",
  layers: [
    ["components", "Components", 30],
    ["front-silkscreen", "Front silkscreen", 12],
    ["front-copper", "Front copper", 6],
    ["board", "Board", 0],
    ["back-copper", "Back copper", -6],
    ["back-silkscreen", "Back silkscreen", -12],
  ].map(([id, label, lift]) => ({
    id,
    label,
    match: id,
    explode: [0, 0, lift],
  })),
  parts: Object.fromEntries(
    data.parts.map((part) => [
      part.ref,
      {
        label: part.mpn,
        facts: [
          ["Value", part.value],
          ["Maker", part.maker],
          ["LCSC", part.id],
          ["PCB position", `${part.x}, ${part.y} mm`],
          ["Model", part.fidelity],
        ],
        href: `/docs/components/records/${part.id.toLowerCase()}/`,
        linkLabel: "Component record",
      },
    ]),
  ),
  views: [
    {
      id: "component-side",
      label: "Component side",
      direction: [0.25, -0.8, 1],
    },
  ],
  scenes: [
    { id: "assembled", label: "Assembled", view: "component-side" },
    { id: "mounted-face", label: "Mounted face", view: "back" },
    { id: "exploded", label: "Exploded", view: "component-side", explode: 1 },
    {
      id: "copper",
      label: "Copper",
      view: "front",
      layers: {
        components: "hide",
        "front-silkscreen": "hide",
        "back-silkscreen": "hide",
        board: "ghost",
      },
    },
  ],
};
parseStageDefinition(definition);

// ── Files ───────────────────────────────────────────────────────────────────

// GLTFExporter reads its own Blob through this browser class.
globalThis.FileReader ??= class {
  readAsArrayBuffer(blob) {
    blob.arrayBuffer().then((result) => {
      this.result = result;
      this.onloadend();
    });
  }
};
const glb = Buffer.from(
  await new GLTFExporter().parseAsync(scene, { binary: true }),
);
if (glb.length > SIZE_LIMIT)
  throw new Error(`zudo-bus.glb has ${glb.length} bytes; the limit is 20 MB`);

const isCheck = process.argv.includes("--check");
const files = {
  "zudo-bus.glb": glb,
  "zudo-bus.stage.json": Buffer.from(
    `${JSON.stringify(definition, null, 2)}\n`,
  ),
};
mkdirSync(models, { recursive: true });
for (const [name, bytes] of Object.entries(files)) {
  const file = path.join(models, name);
  if (!isCheck) writeFileSync(file, bytes);
  else if (!readFileSync(file).equals(bytes))
    throw new Error(`Stale ${name}. Run pnpm previews:3d:generate.`);
  console.log(path.relative(root, file), bytes.length, "bytes");
}
