import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const $ = (s) => document.querySelector(s);
const all = (s) => [...document.querySelectorAll(s)];
const data = JSON.parse($("#preview-data").textContent);
const rad = THREE.MathUtils.degToRad;
const vec = (...v) => new THREE.Vector3(...v);
const viewport = $("#viewport");
const scene = new THREE.Scene();
const camera = new THREE.OrthographicCamera(-100, 100, 50, -50, 0.1, 1000);
const copper = new THREE.Group(),
  silkscreen = new THREE.Group(),
  bodies = new THREE.Group();
const outputs = data.parts.filter((p) => p.id === "C4749189").length;
const size = `${data.bounds[2] - data.bounds[0]} × ${data.bounds[3] - data.bounds[1]} mm`;
$("#product-subtitle").textContent =
  data.revision + " · Eurorack power distribution";
$("#board-facts").textContent = `${size} · ${outputs} keyed outputs`;
$("#stat-parts").textContent = data.parts.length;
$("#stat-layers").textContent = data.copper.length;
$("#stat-thickness").textContent = data.thickness;
let selected = null,
  view = "overview",
  mode = "assembled",
  lift = 0;
const models = new Map();

function mesh(geometry, color) {
  return new THREE.Mesh(
    geometry,
    new THREE.MeshStandardMaterial({
      color,
      roughness: 0.62,
      side: THREE.DoubleSide,
    }),
  );
}
function triangles(points, indices) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(points, 3));
  if (indices) geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function makePart(part) {
  if (!data.models[part.name])
    throw Error("Missing package model for " + part.ref);
  const group = new THREE.Group();
  group.name = part.ref;
  group.userData = part;
  group.position.set(part.x, -part.y, 0);
  group.rotation.z = rad(part.rotation);
  for (const source of data.models[part.name]) {
    const item = mesh(
      triangles(source.points.flat(), source.faces),
      new THREE.Color().setRGB(...source.color, THREE.SRGBColorSpace),
    );
    item.rotation.z = rad(part.modelRotation);
    item.position.set(...part.offset);
    group.add(item);
  }
  models.set(part.ref, group);
  bodies.add(group);
}

function holePath(hole) {
  const path = new THREE.Path();
  const w = hole.width || hole.diameter;
  const h = hole.height || hole.diameter;
  const a = rad(hole.rotation || 0);
  const radius = Math.min(w, h) / 2;
  const half = (Math.max(w, h) - Math.min(w, h)) / 2;
  const vertical = h > w;
  // Capsule holes preserve slotted USB-C mounting drills as well as circles.
  for (let i = 0; i <= 24; i += 1) {
    const angle = (i / 24) * Math.PI * 2;
    let x = Math.cos(angle) * radius;
    let y = Math.sin(angle) * radius;
    if (vertical) y += y >= 0 ? half : -half;
    else x += x >= 0 ? half : -half;
    const px = hole.x + x * Math.cos(a) + y * Math.sin(a);
    const py = -hole.y + x * Math.sin(a) - y * Math.cos(a);
    if (i === 0) path.moveTo(px, py);
    else path.lineTo(px, py);
  }
  path.closePath();
  return path;
}

function silkGeometry(shapes) {
  const path = (points, target) => {
    for (let i = 0; i < points.length; i += 2)
      target[i ? "lineTo" : "moveTo"](points[i], -points[i + 1]);
    return target;
  };
  return new THREE.ShapeGeometry(
    shapes.map(([outer, ...holes]) => {
      const shape = path(outer, new THREE.Shape());
      shape.holes = holes.map((hole) => path(hole, new THREE.Path()));
      return shape;
    }),
  );
}

function mapSurfaceUVs(geometry, board) {
  const positions = geometry.attributes.position;
  const uv = geometry.attributes.uv;
  const [xmin, ymin, xmax, ymax] = board.bounds;
  for (let i = 0; i < positions.count; i += 1) {
    uv.setXY(
      i,
      (positions.getX(i) - xmin) / (xmax - xmin),
      (positions.getY(i) + ymax) / (ymax - ymin),
    );
  }
  return geometry;
}

async function init() {
  const context = document
    .createElement("canvas")
    .getContext("webgl2", { antialias: true, alpha: true });
  if (!context) throw Error("WebGL2 is unavailable in this browser.");
  const renderer = new THREE.WebGLRenderer({
    canvas: context.canvas,
    context,
    alpha: true,
    antialias: true,
  });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  viewport.append(renderer.domElement);
  const render = () => renderer.render(scene, camera);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.addEventListener("change", render);
  controls.minZoom = 0.1;
  controls.maxZoom = 200;
  scene.add(new THREE.HemisphereLight(0xffffff, 0xabbccc, 1.9));
  for (const [x, y, z] of [
    [-1, -2, 3],
    [2, 1, -2],
  ]) {
    const light = new THREE.DirectionalLight(0xfff7e6, 2.1);
    light.position.set(x, y, z);
    scene.add(light);
  }
  const shape = new THREE.Shape(
    data.outline.map(([x, y]) => new THREE.Vector2(x, -y)),
  );
  for (const [x, y, width, height, rotation] of data.holes)
    shape.holes.push(holePath({ x, y, width, height, rotation }));
  for (const loop of data.cutouts)
    shape.holes.push(
      new THREE.Path(loop.map(([x, y]) => new THREE.Vector2(x, -y))),
    );
  const board = mesh(
    new THREE.ExtrudeGeometry(shape, {
      depth: data.thickness,
      bevelEnabled: false,
    }),
    0x205348,
  );
  board.position.z = -data.thickness;
  scene.add(board, copper, silkscreen, bodies);
  for (const [index, { layer, svg }] of data.copper.entries()) {
    const image = new Image();
    image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
    await image.decode();
    const texture = new THREE.Texture(image);
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.needsUpdate = true;
    texture.anisotropy = renderer.capabilities.getMaxAnisotropy();
    const foil = mesh(
      mapSurfaceUVs(new THREE.ShapeGeometry(shape), data),
      0xffffff,
    );
    foil.name = layer;
    foil.material.map = texture;
    foil.material.alphaTest = 0.35;
    foil.position.z = index ? -data.thickness - 0.006 : 0.006;
    copper.add(foil);
    const label = document.createElement("label"),
      input = document.createElement("input");
    input.type = "checkbox";
    input.checked = true;
    input.onchange = () => {
      foil.visible = input.checked;
      render();
    };
    label.append(input, layer);
    $("#layer-controls").append(label);
  }
  for (const [index, { layer, shapes }] of data.silkscreen.entries()) {
    // Unlit triangles keep the ink white and sharp at any zoom, above the copper artwork.
    const ink = new THREE.Mesh(
      silkGeometry(shapes),
      new THREE.MeshBasicMaterial({ color: 0xf4f5f0, side: THREE.DoubleSide }),
    );
    ink.name = layer;
    ink.position.z = index ? -data.thickness - 0.012 : 0.012;
    silkscreen.add(ink);
  }
  for (const part of data.parts) makePart(part);
  const highlight = new THREE.Box3Helper(new THREE.Box3(), 0xffcd53);
  scene.add(highlight);
  highlight.visible = false;
  function frame() {
    const w = viewport.clientWidth,
      h = viewport.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    const directions = {
      overview: [0.45, -1.15, 1.2],
      front: [0, 0, 1],
      back: [0, 0, -1],
      side: [0, -1, 0],
    };
    const box = new THREE.Box3().setFromObject(board);
    if (bodies.visible) box.expandByObject(bodies);
    const center = box.getCenter(vec());
    camera.up.set(0, 1, 0);
    if (view === "side") camera.up.set(0, 0, 1);
    controls.target.copy(center);
    camera.position
      .copy(center)
      .addScaledVector(vec(...directions[view]).normalize(), 350);
    camera.lookAt(center);
    camera.updateMatrixWorld();
    const projected = box
      .clone()
      .applyMatrix4(camera.matrixWorldInverse)
      .getSize(vec());
    const height = Math.max((projected.x * h) / w, projected.y, 30) * 1.13;
    camera.left = (-height * w) / h / 2;
    camera.right = -camera.left;
    camera.top = height / 2;
    camera.bottom = -camera.top;
    camera.zoom = 1;
    camera.updateProjectionMatrix();
    controls.update();
    render();
  }
  function refresh() {
    bodies.visible = $("#components-toggle").checked;
    copper.visible = $("#copper-toggle").checked;
    silkscreen.visible = $("#silkscreen-toggle").checked;
    bodies.position.z = lift;
    for (const item of [
      board,
      ...bodies.children.flatMap((g) => g.children),
    ]) {
      item.material.transparent = mode === "xray";
      item.material.opacity =
        mode !== "xray" ? 1 : item === board ? 0.14 : 0.34;
      item.material.depthWrite = mode !== "xray";
    }
    $("#explode").value = lift;
    $("#explode-value").value = lift + " mm";
    for (const b of all("[data-view]"))
      b.setAttribute("aria-pressed", String(view === b.dataset.view));
    for (const b of all("[data-mode]"))
      b.setAttribute("aria-pressed", String(mode === b.dataset.mode));
    $("#assembly-title").textContent =
      { assembled: "Assembled", exploded: "Exploded", xray: "X-ray" }[mode] +
      " · " +
      view;
    highlight.visible = !!selected && bodies.visible;
    if (selected) highlight.box.setFromObject(selected).expandByScalar(0.35);
    frame();
    if (highlight.visible) focus();
  }
  function setMode(name, amount = name === "exploded" ? 30 : 0) {
    mode = name;
    lift = amount;
    refresh();
  }
  for (const b of all("[data-view]"))
    b.onclick = () => {
      view = b.dataset.view;
      refresh();
    };
  for (const b of all("[data-mode]")) b.onclick = () => setMode(b.dataset.mode);
  for (const el of all(".checkbox-row input")) el.onchange = refresh;
  $("#explode").oninput = (event) =>
    setMode(
      +event.target.value ? "exploded" : "assembled",
      +event.target.value,
    );
  function panel(open) {
    $("#controls").classList.toggle("mobile-open", open);
    $("#controls-toggle").setAttribute("aria-expanded", String(open));
  }
  $("#controls-toggle").onclick = () =>
    panel(!$("#controls").classList.contains("mobile-open"));
  function clear() {
    selected = null;
    highlight.visible = false;
    $("#details").hidden = true;
    render();
  }
  $("#close-details").onclick = clear;
  $("#reset").onclick = () => {
    clear();
    panel(false);
    $("#part-search").value = "";
    $("#search-results").replaceChildren();
    for (const input of all("input[type=checkbox]")) input.checked = true;
    for (const layer of copper.children) layer.visible = true;
    view = "overview";
    setMode("assembled");
  };
  function focus() {
    if (!bodies.visible) {
      $("#components-toggle").checked = true;
      refresh();
      return;
    }
    const target = highlight.box.getCenter(vec());
    camera.position.add(target.clone().sub(controls.target));
    controls.target.copy(target);
    camera.zoom = Math.max(
      1,
      Math.min(camera.right, camera.top) /
        Math.max(3, highlight.box.getSize(vec()).length() * 0.7),
    );
    camera.updateProjectionMatrix();
    controls.update();
    render();
  }
  $("#focus-part").onclick = focus;
  function select(group) {
    selected = group;
    const p = group.userData;
    panel(false);
    $("#details").hidden = false;
    $("#components-toggle").checked = true;
    $("#part-ref").textContent = p.ref;
    $("#part-value").textContent = p.mpn;
    $("#part-board").textContent = p.id + " · " + p.value;
    $("#part-facts").replaceChildren();
    for (const [name, value] of Object.entries({
      Maker: p.maker,
      Position: p.x + ", " + p.y + " mm",
      Rotation: p.rotation + "°",
      Model: p.name,
    })) {
      const term = document.createElement("dt"),
        description = document.createElement("dd");
      term.textContent = name;
      description.textContent = value;
      $("#part-facts").append(term, description);
    }
    $("#part-note").textContent =
      p.fidelity + ". Check the component drawing before assembly.";
    const path = "/docs/components/records/" + p.id.toLowerCase() + "/";
    $("#part-source").href =
      location.protocol === "file:"
        ? "https://zudo-bus.zudolab.dev" + path
        : path;
    refresh();
    $("#focus-part").focus({ preventScroll: true });
  }
  $("#part-search").oninput = (e) => {
    const q = e.target.value.trim().toLowerCase(),
      results = $("#search-results");
    results.replaceChildren();
    if (!q) return;
    for (const group of models.values()) {
      const p = group.userData;
      if (
        ![p.ref, p.value, p.id, p.mpn, p.maker].some((v) =>
          v.toLowerCase().includes(q),
        )
      )
        continue;
      const b = document.createElement("button");
      b.textContent = p.ref + " · " + p.mpn;
      b.onclick = () => select(group);
      results.append(b);
    }
    if (!results.children.length)
      results.textContent = "No matching component.";
  };
  let start;
  viewport.onpointerdown = (e) => {
    start = [e.clientX, e.clientY];
  };
  viewport.onclick = (e) => {
    if (
      !bodies.visible ||
      !start ||
      Math.hypot(e.clientX - start[0], e.clientY - start[1]) > 5
    )
      return;
    const rect = viewport.getBoundingClientRect(),
      ray = new THREE.Raycaster();
    ray.setFromCamera(
      new THREE.Vector2(
        (2 * (e.clientX - rect.left)) / rect.width - 1,
        1 - (2 * (e.clientY - rect.top)) / rect.height,
      ),
      camera,
    );
    const hit = ray.intersectObject(bodies, true)[0];
    if (hit) select(hit.object.parent);
  };
  $("#source-list").textContent = Object.entries(data.inputs)
    .map(([p, d]) => p + "\n" + d)
    .join("\n\n");
  $("#about-open").onclick = () => $("#about").showModal();
  $("#about-close").onclick = () => $("#about").close();
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !$("#about").open) {
      clear();
      panel(false);
    }
  });
  const requested = new URLSearchParams(location.search)
    .get("ref")
    ?.trim()
    .toUpperCase();
  let firstFrame = true;
  new ResizeObserver(() => {
    frame();
    if (highlight.visible) focus();
    if (firstFrame && models.has(requested)) {
      select(models.get(requested));
    }
    firstFrame = false;
  }).observe(viewport);
  refresh();
  $("#loading").hidden = true;
  $("#status-text").textContent = "Offline assembly · WebGL2";
  window.__preview = {
    ready: true,
    board,
    bodies,
    copper,
    silkscreen,
    camera,
    controls,
    models,
  };
}
function fallback(error) {
  $("#loading").hidden = false;
  $("#loading .loader").hidden = true;
  $("#loading-message").textContent =
    error.message +
    ` ${outputs} keyed outputs with screw terminals at both ends.`;
  const link = document.createElement("a");
  link.href = "https://zudo-bus.zudolab.dev/docs/assembly/";
  link.textContent = "Read the board documentation";
  $("#loading-message").append(link);
  window.__preview = { ready: false, error: error.message };
}
init().catch(fallback);
