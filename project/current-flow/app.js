import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { steps, roles } from './steps.js';

const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
const C = { p12: 0xc3e834, n12: 0xff6455, p5: 0x6fd3ff, gnd: 0xf5efdc };
const NAMES = { p12: '+12V', n12: '−12V', p5: '+5V', gnd: 'GND' };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const state = { step: 0, playing: !calm, solid: false, off: new Set(), rev: 'ok', guard: 'normal', far: 'J106' };
const val = (v, d) => (typeof v === 'function' ? v(state) : v) ?? d;
let view = null; // set once the 3D scene is ready

/* ---------- text panel: works even if 3D cannot start ---------- */
$('#chapter').innerHTML = steps.map((s, i) => `<option value="${i}">${s.title}</option>`).join('');
$('#tools').innerHTML = Object.keys(NAMES).map(k => `<button data-net="${k}" style="--c:#${C[k].toString(16)}"><i></i>${NAMES[k]}</button>`).join('')
  + '<span class="gap"></span><button id="solid"></button><button id="play"></button><button id="home">視点を戻す</button>';
function go(i, push = true) {
  i = Math.max(0, Math.min(steps.length - 1, i));
  state.step = i; Object.assign(state, steps[i].states); state.off.clear(); state.solid = false;
  $('#body').innerHTML = `<h2>${steps[i].title}</h2>${steps[i].html}`; $('#body').scrollTop = 0;
  $('#chapter').value = i; $('#count').textContent = `${i + 1} / ${steps.length}`;
  $('#prev').disabled = !i; $('#next').textContent = i === steps.length - 1 ? '最初に戻る' : '次へ';
  $('#part').hidden = true;
  if (push) history.replaceState(null, '', '#' + steps[i].id);
  sync(); view?.apply(true);
}
function sync() {
  for (const k of ['rev', 'guard', 'far']) {
    for (const b of all(`#body [data-${k}]`)) b.setAttribute('aria-pressed', b.dataset[k] === state[k]);
  }
  for (const e of all('[data-when]')) { const [k, v] = e.dataset.when.split(':'); e.hidden = state[k] !== v; }
  for (const b of all('[data-net]')) b.setAttribute('aria-pressed', !state.off.has(b.dataset.net));
  $('#play').textContent = state.playing ? '光を止める' : '光を動かす';
  $('#solid').textContent = state.solid ? '部品を透かす' : '部品をくっきり';
}
$('#prev').onclick = () => go(state.step - 1);
$('#next').onclick = () => go(state.step === steps.length - 1 ? 0 : state.step + 1);
$('#chapter').onchange = e => go(+e.target.value);
$('#body').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  if ('follow' in b.dataset) return view?.follow();
  for (const k of ['rev', 'guard', 'far']) if (b.dataset[k]) { state[k] = b.dataset[k]; sync(); view?.apply(k !== 'far'); }
};
$('#tools').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.net) { state.off.has(b.dataset.net) ? state.off.delete(b.dataset.net) : state.off.add(b.dataset.net); }
  if (b.id === 'solid') state.solid = !state.solid;
  if (b.id === 'play') state.playing = !state.playing;
  sync(); view?.apply(b.id === 'home');
};
addEventListener('keydown', e => {
  if (/SELECT|INPUT/.test(e.target.tagName)) return;
  if (e.key === 'ArrowRight') go(state.step + 1); if (e.key === 'ArrowLeft') go(state.step - 1);
});
const fromHash = () => Math.max(0, steps.findIndex(s => '#' + s.id === location.hash));
addEventListener('hashchange', () => { if (fromHash() !== state.step) go(fromHash(), false); });
go(fromHash(), false);

/* ---------- 3D ---------- */
async function load() {
  const res = await fetch('scene.json'); if (!res.ok) throw Error('scene.json ' + res.status);
  const reader = res.body.getReader(), chunks = []; let got = 0;
  for (;;) {
    const { done, value } = await reader.read(); if (done) break;
    chunks.push(value); got += value.length;
    $('#bar').style.width = Math.min(100, got / 20200) + '%'; // file is about 2.02 MB
    $('#msg').textContent = `基板の3Dデータを読み込んでいます（${(got / 1e6).toFixed(1)} MB）`;
  }
  return JSON.parse(await new Blob(chunks).text());
}
const V = (x, y, z) => new THREE.Vector3(x, -y, z); // KiCad Y down to scene Y up
const T = 1.6, Z = [.32, -T - .32];

function build(data) {
  const stage = $('#stage');
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setClearColor(0x1c2826);
  stage.prepend(renderer.domElement);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(26, 1, 1, 4000);
  camera.up.set(0, 0, 1);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = false; controls.minDistance = 12; controls.maxDistance = 1500;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x9fb5ab, 2));
  for (const [x, y, z, i] of [[-1, -2, 3, 2.1], [2, 1, -2, 1.6]]) { const l = new THREE.DirectionalLight(0xfff7e6, i); l.position.set(x, y, z); scene.add(l); }

  // board
  const shape = new THREE.Shape(data.outline.map(([x, y]) => new THREE.Vector2(x, -y)));
  for (const [x, y, w, h, r] of data.holes) {
    const a = THREE.MathUtils.degToRad(r || 0), R = Math.min(w, h) / 2, half = (Math.max(w, h) - 2 * R) / 2, p = new THREE.Path();
    for (let i = 0; i < 20; i++) {
      const t = i / 20 * Math.PI * 2; let u = Math.cos(t) * R, v = Math.sin(t) * R;
      if (h > w) v += v >= 0 ? half : -half; else u += u >= 0 ? half : -half;
      p[i ? 'lineTo' : 'moveTo'](x + u * Math.cos(a) + v * Math.sin(a), -y + u * Math.sin(a) - v * Math.cos(a));
    }
    p.closePath(); shape.holes.push(p);
  }
  const board = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: T, bevelEnabled: false }), new THREE.MeshStandardMaterial({ color: 0x1f5c4c, roughness: .7 }));
  board.position.z = -T; scene.add(board);
  const flat = new THREE.ShapeGeometry(shape), pos = flat.attributes.position, uv = flat.attributes.uv;
  for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / 220, (pos.getY(i) + 44) / 46);
  function art(face, nets, color, z, scale) { // copper artwork rasterised from the PCB's own polygons
    const mat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, transparent: true});
    const m = new THREE.Mesh(flat, mat); m.position.z = face ? -T - z : z; m.renderOrder = z > .01 ? 2 : 1; m.visible = false; scene.add(m);
    const img = new Image();
    img.onload = () => {
      const c = document.createElement('canvas'); c.width = 220 * scale; c.height = 46 * scale; c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      mat.map = new THREE.CanvasTexture(c); mat.map.colorSpace = THREE.SRGBColorSpace; mat.map.anisotropy = renderer.capabilities.getMaxAnisotropy();
      mat.needsUpdate = true; m.visible = true; dirty = true;
    };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${220 * scale}" height="${46 * scale}" viewBox="0 -2 220 46"><g fill="${color}" stroke="${color}" stroke-width="0" stroke-linecap="round" stroke-linejoin="round">${nets.map(n => data.copper[n][face]).join('')}</g></svg>`);
    return m;
  }
  let dirty = true;
  for (const f of [0, 1]) art(f, Object.keys(data.copper), '#357f69', .006, 14);
  const tint = {};
  const tintNet = (net, key) => tint[net] ??= [0, 1].map(f => art(f, [net], '#8c9a78', .012, 10));
  data.silk.forEach(({ shapes }, i) => {
    const path = (pts, t) => { for (let k = 0; k < pts.length; k += 2) t[k ? 'lineTo' : 'moveTo'](pts[k], -pts[k + 1]); return t; };
    const ink = new THREE.Mesh(new THREE.ShapeGeometry(shapes.map(([o, ...h]) => { const s = path(o, new THREE.Shape()); s.holes = h.map(x => path(x, new THREE.Path())); return s; })),
      new THREE.MeshBasicMaterial({ color: 0xdfe6dc, side: THREE.DoubleSide, transparent: true }));
    ink.position.z = i ? -T - .02 : .02; ink.renderOrder = 3; scene.add(ink);
  });

  // components
  const geos = {}, parts = {}, bodies = new THREE.Group(); scene.add(bodies);
  for (const p of data.parts) {
    geos[p.name] ??= data.models[p.name].map(s => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(s.points.flat(), 3)); g.setIndex(s.faces); g.computeVertexNormals(); return [g, new THREE.Color().setRGB(...s.color, THREE.SRGBColorSpace)]; });
    const g = new THREE.Group(); g.position.set(p.x, -p.y, 0); g.rotation.z = THREE.MathUtils.degToRad(p.rotation); g.userData = p;
    for (const [geo, color] of geos[p.name]) {
      const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, roughness: .62, side: THREE.DoubleSide }));
      m.rotation.z = THREE.MathUtils.degToRad(p.modelRotation); m.position.set(...p.offset); g.add(m);
    }
    bodies.add(g); parts[p.ref] = g;
  }

  // Schematic surroundings: one supply box per end and one block per module. Not to scale.
  const ghost = (x, y, w, h, d) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color: 0x71857d, roughness: .8, transparent: true, opacity: .5, depthWrite: false }));
    m.position.copy(V(x, y, d / 2 - 2)); m.add(new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry), new THREE.LineBasicMaterial({ color: 0xc9d6cf }))); scene.add(m); return m;
  };
  const psu = { L: ghost(-34, 21, 22, 46, 13), R: ghost(254, 21, 22, 46, 13) }, mods = {};
  for (let i = 0; i < 12; i++) mods['J' + (101 + i)] = ghost(43 + 30 * (i % 6), i < 6 ? 62 : -20, 24, 11, 9);

  /* ---- flow paths: board legs come solved from scene.json, off-board legs are drawn here ---- */
  const F = data.flow, board3 = runs => runs.flatMap(([l, pts]) => pts.map(([x, y]) => V(x, y, Z[l])));
  const curve = (pts, n = 14) => new THREE.CatmullRomCurve3(pts.map(p => V(...p)), false, 'centripetal').getPoints(n);
  const TERM = { p12: ['P2', 'P8', 2], p5: ['P2', 'P8', 1], n12: ['P1', 'P7', 2], gnd: ['P1', 'P7', 1] };
  function wire(key, side) { // from supply to the bottom of the terminal pin
    const [l, r, pin] = TERM[key], [x, y] = data.pads[`${side === 'L' ? l : r}.${pin}`], top = y < 20, e = top ? -1 : 1, edge = top ? 0 : 42;
    const s = side === 'L' ? -1 : 1, off = key === 'p12' || key === 'gnd' ? (side === 'L' ? 3 : 9) : (side === 'L' ? 9 : 3);
    const px = side === 'L' ? -24 : 244, py = top ? 4 + off * .8 : 38 - off * .8;
    return curve([[px, py, 4], [px - s * 8, py + e * 1, 4], [x + s * 9, edge + e * (14 - off), 4], [x, edge + e * (9 - off * .4), 4], [x, edge, 4], [x, y, 3.5], [x, y, .4]], 34);
  }
  function lead(end, j, slot) { // from a header pin through its cable to the module block
    const i = +j.slice(1) - 101, cx = 43 + 30 * (i % 6), low = i < 6, x = end.x, y = -end.y;
    return curve([[x, y, .4], [x, y, 5], [x, low ? 45 : -3, 5.5], [cx + (x - cx) * .7, low ? 52 : -10, 6], [cx + (x - cx) * .6 + slot, low ? 57 : -15, 3]], 20);
  }
  const through = (a, b) => [a, new THREE.Vector3(a.x, a.y, .9), new THREE.Vector3(b.x, b.y, .9), b]; // inside the MOSFET package
  const cat = (...legs) => legs.flat();
  const JGND = i => 'J' + (101 + Math.floor(i / 4));
  function rail(key, side, only) {
    const list = F.rail[key], ins = F.in[key + side];
    // Pair every solved input line with the output line that starts nearest across the package.
    const inX = ins.map(board3).sort((a, b) => a.at(-1).x - b.at(-1).x), order = list.map((r, i) => i).sort((a, b) => list[a][1][0][1][0][0] - list[b][1][0][1][0][0]);
    return order.map((i, k) => {
      const [j, runs] = list[i]; if (only && !only.includes(j)) return null;
      const out = board3(runs), into = inX[k];
      const pts = cat(wire(key, side), into, through(into.at(-1), out[0]), out, lead(out.at(-1), j, 0));
      return { key, pts: key === 'n12' ? pts.reverse() : pts, j };
    }).filter(Boolean);
  }
  const ground = (side, only, rev) => F.gnd[side].map((runs, i) => {
    const j = JGND(i); if (only && !only.includes(j)) return null;
    const p = board3(runs), pts = cat(lead(p[0], j, 1.2).reverse(), p, wire('gnd', side).reverse());
    return { key: 'gnd', pts: rev ? pts.reverse() : pts, j };
  }).filter(Boolean);
  const hop = (a, b, z = .9) => through(a.at(-1), b[0]).map((p, i) => i % 3 ? p.setZ(z) : p);
  const chain = (names, keys, extra = 0) => F.side[names[0]].map((_, i) => {
    const legs = names.map(n => board3(F.side[n][i])), out = [];
    legs.forEach((leg, k) => { if (k) out.push({ key: keys[k], pts: hop(legs[k - 1], leg) }); out.push({ key: keys[k], pts: leg, }); });
    return out;
  }).flat();
  function resolve(name) {
    const [key, at] = name.split('@'), only = at?.split(',');
    if (key === 'gnd' || key === 'gndR') return ground(key === 'gnd' ? 'L' : 'R', only);
    if (key === 'gndrev') return ground('L', only, true);
    if (key === 'blocked') return ['p12', 'p5'].flatMap(k => F.in[k + 'L'].map(r => ({ key: k, pts: cat(wire(k, 'L'), board3(r)), still: 1 })));
    if (key === 'wires') return Object.keys(TERM).map(k => ({ key: k, pts: wire(k, 'L'), still: 1 }));
    if (key === 'led') return [...chain(['led2a', 'led2b', 'led2c'], ['p12', 'p12', 'gnd']), ...chain(['led3a', 'led3b', 'led3c'], ['p5', 'p5', 'gnd']), ...chain(['led1c', 'led1b', 'led1a'], ['gnd', 'n12', 'n12'])];
    if (key === 'tvs') return [...F.in.p12L.slice(0, 60).filter((_, i) => i % 12 === 0).map(r => ({ key: 'p12', pts: cat(wire('p12', 'L'), board3(r)) })),
      ...F.side.tvsa.map((r, i) => { const o = board3(r); return { key: 'p12', pts: [new THREE.Vector3(o[0].x, -33.3, .3), new THREE.Vector3(o[0].x, -33.3, .9), new THREE.Vector3(o[0].x, o[0].y, .9), ...o] }; }),
      ...F.side.tvsb.map((r, i) => { const a = board3(F.side.tvsa[i]), b = board3(r); return { key: 'gnd', pts: cat(hop(a, b), b, wire('gnd', 'L').reverse()) }; })];
    if (key === 'cap') return F.side.capa.flatMap((r, i) => { const a = board3(r), b = board3(F.side.capb[i]), up = lead(a.at(-1), 'J103', 0), dn = lead(b[0], 'J103', 0).reverse();
      return [{ key: 'p12', pts: cat(a, up) }, { key: 'gnd', pts: cat(dn, b, hop(b, a)) }]; });
    return rail(key.replace('R', ''), key.endsWith('R') ? 'R' : 'L', only);
  }

  /* ---- tubes whose width is set in the shader, with a pulse that travels along arc length ---- */
  const uni = { time: { value: 0 }, radius: { value: .2 } };
  const material = hidden => new THREE.ShaderMaterial({
    uniforms: { ...uni, alpha: { value: hidden ? .3 : 1 } }, transparent: hidden, depthTest: !hidden, depthWrite: !hidden,
    vertexShader: `attribute vec3 dir;attribute vec3 tone;attribute float s;attribute float still;varying float vs;varying vec3 vc;varying float vk;uniform float radius;
void main(){vs=s;vc=tone;vk=still;gl_Position=projectionMatrix*modelViewMatrix*vec4(position+dir*radius,1.);}`,
    fragmentShader: `varying float vs;varying vec3 vc;varying float vk;uniform float time;uniform float alpha;
void main(){float p=fract((vs-time*18.)/13.);float g=smoothstep(.55,1.,p);vec3 c=vk>.5?mix(vc,vec3(.45),.55):mix(vc*.8,mix(vc,vec3(1.),.45),g);
gl_FragColor=vec4(c,alpha*(vk>.5?.8:mix(.55,1.,g)));}`,
  });
  const mats = [material(false), material(true)]; let flow = null, paths = [];
  function tubes(list) {
    const P = [], D = [], K = [], S = [], Q = [], I = [], N = 5, up = new THREE.Vector3(0, 0, 1), c = new THREE.Color();
    list.forEach(({ key, pts, still }, li) => {
      pts = pts.filter((p, i) => !i || p.distanceToSquared(pts[i - 1]) > 1e-4); c.setHex(C[key]).convertLinearToSRGB();
      let s = li * 5.3; const base = P.length / 3;
      pts.forEach((p, i) => {
        const t = pts[Math.min(i + 1, pts.length - 1)].clone().sub(pts[Math.max(i - 1, 0)]).normalize();
        const a = new THREE.Vector3().crossVectors(t, Math.abs(t.z) > .9 ? new THREE.Vector3(1, 0, 0) : up).normalize(), b = new THREE.Vector3().crossVectors(t, a);
        if (i) s += p.distanceTo(pts[i - 1]);
        for (let k = 0; k < N; k++) {
          const w = k / N * Math.PI * 2, d = a.clone().multiplyScalar(Math.cos(w)).addScaledVector(b, Math.sin(w));
          P.push(p.x, p.y, p.z); D.push(d.x, d.y, d.z); K.push(c.r, c.g, c.b); S.push(s); Q.push(still ? 1 : 0);
          if (i) { const n = base + i * N + k, m = base + i * N + (k + 1) % N; I.push(n, m, n - N, m, m - N, n - N); }
        }
      });
    });
    const g = new THREE.BufferGeometry();
    for (const [n, a, z] of [['position', P, 3], ['dir', D, 3], ['tone', K, 3], ['s', S, 1], ['still', Q, 1]]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, z));
    g.setIndex(I); return g;
  }

  /* ---- camera ---- */
  function fit(step) {
    const [x0, y0, x1, y1] = val(step.box), tall = camera.aspect < 1 && step.tall;
    const dir = new THREE.Vector3(...(tall || step.dir)).normalize(), target = V((x0 + x1) / 2, (y0 + y1) / 2, 2);
    const right = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 0, 1), dir).normalize(), up = new THREE.Vector3().crossVectors(dir, right);
    // Two passes: centre the projected corners, then back off until every corner is inside the frame.
    let dist = 600; const th = Math.tan(camera.fov * Math.PI / 360), tw = th * camera.aspect, m = .9, bar = ($('#tools').offsetHeight + 12) / stage.clientHeight;
    for (let n = 0; n < 30; n++) {
      let a = [1e9, -1e9, 1e9, -1e9], need = 0;
      for (const x of [x0, x1]) for (const y of [y0, y1]) for (const z of [-2, 9]) {
        const p = V(x, y, z).sub(target), d = p.dot(dir), u = p.dot(right), v = p.dot(up);
        need = Math.max(need, Math.abs(u) / (tw * m) + d, Math.abs(v) / (th * m * (1 - bar)) + d);
        const w = Math.max(1, dist - d); a = [Math.min(a[0], u / w), Math.max(a[1], u / w), Math.min(a[2], v / w), Math.max(a[3], v / w)];
      }
      target.addScaledVector(right, (a[0] + a[1]) / 2 * dist * .7).addScaledVector(up, (a[2] + a[3]) / 2 * dist * .7); dist = need;
    }
    target.addScaledVector(up, -dist * th * bar); // leave room for the tool row
    return { target, position: target.clone().addScaledVector(dir, dist) };
  }
  let tween = null, chase = null;
  function fly(to) {
    chase = null;
    if (calm) { camera.position.copy(to.position); controls.target.copy(to.target); controls.update(); dirty = true; return; }
    const o0 = new THREE.Spherical().setFromVector3(swap(camera.position.clone().sub(controls.target))), o1 = new THREE.Spherical().setFromVector3(swap(to.position.clone().sub(to.target)));
    let d = o1.theta - o0.theta; d -= Math.round(d / (2 * Math.PI)) * 2 * Math.PI;
    tween = { t: 0, a: controls.target.clone(), b: to.target, o0, o1, d };
  }
  const swap = v => new THREE.Vector3(v.x, v.z, -v.y), unswap = v => new THREE.Vector3(v.x, -v.z, v.y); // Spherical assumes Y up
  controls.addEventListener('start', () => { tween = chase = null; });
  controls.addEventListener('change', () => { dirty = true; });

  /* ---- labels ---- */
  let labels = [], outline = [];
  function setLabels(list) {
    const box = $('#labels'); box.innerHTML = '<svg>' + '<line></line>'.repeat(list.length) + '</svg>';
    labels = list.map(([text, x, y, z], i) => { const el = document.createElement('div'); el.textContent = text; box.append(el); return { el, line: box.querySelectorAll('line')[i], p: V(x, y, z), w: el.offsetWidth, h: el.offsetHeight }; });
  }
  function drawLabels() {
    const W = stage.clientWidth, H = stage.clientHeight, floor = H - $('#tools').offsetHeight - 16, used = [];
    const items = labels.map(l => { const q = l.p.clone().project(camera); return { l, x: (q.x + 1) / 2 * W, y: (1 - q.y) / 2 * H, on: q.z < 1 && Math.abs(q.x) < 1 && Math.abs(q.y) < 1 }; }).sort((a, b) => b.y - a.y);
    for (const { l, x, y, on } of items) {
      l.el.style.visibility = l.line.style.visibility = on ? '' : 'hidden'; if (!on) continue;
      const left = Math.max(6, Math.min(W - l.w - 6, x - l.w / 2)); let top = Math.min(floor - l.h, Math.max(6, y - l.h - 22));
      for (let n = 0; n < 12; n++) { const hit = used.find(u => left < u[0] + u[2] + 4 && left + l.w + 4 > u[0] && top < u[1] + u[3] + 4 && top + l.h + 4 > u[1]); if (!hit) break; top = hit[1] - l.h - 5; }
      used.push([left, top, l.w, l.h]); l.el.style.transform = `translate(${left}px,${top}px)`;
      for (const [k, v] of [['x1', left + l.w / 2], ['y1', top + l.h], ['x2', x], ['y2', y]]) l.line.setAttribute(k, v);
    }
  }

  /* ---- apply a step ---- */
  function apply(move) {
    const step = steps[state.step], fade = state.solid ? [] : val(step.fade, []), hi = val(step.hi, []);
    paths = val(step.flows, []).flatMap(resolve);
    const shown = paths.filter(p => !state.off.has(p.key));
    if (flow) { scene.remove(flow); flow.children[0].geometry.dispose(); }
    flow = new THREE.Group(); const g = tubes(shown); mats.forEach((m, i) => { const o = new THREE.Mesh(g, m); o.renderOrder = i ? 9 : 1; o.frustumCulled = false; flow.add(o); }); scene.add(flow);
    for (const [ref, group] of Object.entries(parts)) for (const mesh of group.children) {
      const m = mesh.material; mesh.renderOrder = fade.includes(ref) ? 5 : 0;
      const f = fade.includes(ref); m.transparent = f; m.opacity = f ? (hi.includes(ref) ? .42 : .2) : 1; m.depthWrite = !f;
      m.emissive.setHex(hi.includes(ref) ? 0xffa82e : 0); m.emissiveIntensity = ref[0] === 'P' ? 0 : .42; m.needsUpdate = true;
    }
    outline.forEach(o => { scene.remove(o); o.geometry.dispose(); });
    outline = hi.map(ref => { const o = new THREE.Box3Helper(new THREE.Box3().setFromObject(parts[ref]).expandByScalar(.3), 0xffb84d); scene.add(o); return o; });
    psu.L.visible = step.psu === 1; psu.R.visible = step.psu === 2;
    const on = val(step.mods, []); for (const [j, m] of Object.entries(mods)) m.visible = on === 1 || (Array.isArray(on) && on.includes(j));
    for (const a of Object.values(tint)) a.forEach(m => { m.material.opacity = 0; });
    if (step.net) tintNet(step.net[0]).forEach(m => { m.material.opacity = 1; });
    setLabels(val(step.labels, [])); if (move) fly(fit(step)); dirty = true;
  }
  function follow() {
    const legs = ['p12', 'gnd'].map(k => paths.find(p => p.key === k)?.pts); if (!legs[0]) return;
    const pts = [...legs[0], ...legs[1]], sm = pts.filter((p, i) => !i || p.distanceTo(pts[i - 1]) > .02), len = [0];
    for (let i = 1; i < sm.length; i++) len.push(len[i - 1] + sm[i].distanceTo(sm[i - 1]));
    tween = null; chase = { sm, len, t: 0, back: fit(steps[state.step]) };
  }
  const at = (c, d) => { let i = c.len.findIndex(l => l >= d); if (i < 1) i = i < 0 ? c.sm.length - 1 : 1; return c.sm[i - 1].clone().lerp(c.sm[i], (d - c.len[i - 1]) / (c.len[i] - c.len[i - 1] || 1)); };

  /* ---- picking ---- */
  let down; const ray = new THREE.Raycaster(), el = renderer.domElement;
  el.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  el.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    const r = el.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), camera);
    const hit = ray.intersectObject(bodies, true)[0]; $('#part').hidden = !hit; if (!hit) return;
    const p = hit.object.parent.userData; $('#part').innerHTML = '<b><span></span><button aria-label="閉じる">×</button></b><p></p>';
    $('#part span').textContent = `${p.ref}（${p.mpn}）`; $('#part p').textContent = roles.find(([re]) => re.test(p.ref))[1]; $('#part button').onclick = () => { $('#part').hidden = true; };
  });

  let first = true, last = 0;
  const sizer = new ResizeObserver(() => {
    const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    const f = fit(steps[state.step]); camera.position.copy(f.position); controls.target.copy(f.target); tween = null; controls.update();
    if (first) { first = false; apply(false); } dirty = true;
  });
  sizer.observe(stage);
  renderer.setAnimationLoop(now => {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    if (tween) {
      tween.t = Math.min(1, tween.t + dt / 1.5); const k = tween.t * tween.t * (3 - 2 * tween.t), { a, b, o0, o1, d } = tween;
      const o = new THREE.Spherical(o0.radius * (o1.radius / o0.radius) ** k, o0.phi + (o1.phi - o0.phi) * k, o0.theta + d * k);
      controls.target.lerpVectors(a, b, k); camera.position.copy(unswap(new THREE.Vector3().setFromSpherical(o))).add(controls.target); controls.update(); if (tween?.t === 1) tween = null; dirty = true;
    }
    if (chase) {
      const c = chase, total = c.len.at(-1); c.t += dt * 21;
      if (c.t >= total) fly(c.back);
      else {
        const p = at(c, c.t), q = p.clone().add(new THREE.Vector3(-8, -46, p.z < -1 ? 30 : 52)), e = 1 - Math.exp(-dt * 2.6);
        controls.target.lerp(p, e); camera.position.lerp(q, e); controls.update(); dirty = true;
      }
    }
    if (state.playing && flow?.children[0].geometry.index?.count) { uni.time.value += dt; dirty = true; }
    if (!dirty) return; dirty = false;
    // about 1.5 px wide at any zoom, but never wider than a real pad
    uni.radius.value = Math.min(.3, camera.position.distanceTo(controls.target) * Math.tan(camera.fov * Math.PI / 360) * 2 / stage.clientHeight * 1.35);
    camera.near = Math.max(1, camera.position.distanceTo(controls.target) * .08); camera.updateProjectionMatrix();
    renderer.render(scene, camera); drawLabels();
  });
  window.__view = { camera, state, controls, get chasing() { return chase && chase.t / chase.len.at(-1); }, get flying() { return !!tween || !!chase; } };
  return { apply, follow };
}
load().then(d => { view = build(d); $('#load').hidden = true; }).catch(e => {
  console.error(e); $('#msg').textContent = 'この環境では3D表示を開始できませんでした。解説の文章はこのまま読めます。'; $('#load span').hidden = true;
});
