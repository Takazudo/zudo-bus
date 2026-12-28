import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { chromium } from "playwright";
import { serveDist } from "../../scripts/serve-dist.mjs";

process.chdir(path.resolve(import.meta.dirname, "../.."));
const isCapture = process.argv.includes("--capture");
const definition = JSON.parse(
  readFileSync("doc/dist/models/zudo-bus.stage.json", "utf8"),
);
const placements = JSON.parse(readFileSync("components/placements.json"));
const refs = Object.keys(definition.parts);
assert.equal(refs.length, 59);

/** The links that the record pages publish, by reference. */
const links = new Map();
for (const part of Object.values(definition.parts)) {
  const html = readFileSync(`doc/dist${part.href}index.html`, "utf8");
  for (const [, href, ref] of html.matchAll(
    /href="(\/docs\/assembly\/\?stage-assembly=selected:([^;"]+);[^"]+)"/g,
  ))
    links.set(ref, href);
}
assert.deepEqual([...links.keys()].sort(), [...refs].sort());

/** Where a point on the board's top face lands, by the viewer's own camera rules. */
function project([x, y], href, { width, height }, inset) {
  const [tx, ty, tz, , elevation, visible] = /camera:([-\d.,]+)/
    .exec(href)[1]
    .split(",")
    .map(Number);
  const [dx, dy, dz] = [x - tx, y - ty, -tz];
  const up = dy * Math.cos(elevation) - dz * Math.sin(elevation);
  const toward = dy * Math.sin(elevation) + dz * Math.cos(elevation);
  const distance = visible / 2 / Math.tan((14 * Math.PI) / 180);
  const scale = (height / visible) * (distance / (distance - toward));
  return { x: (width + inset) / 2 + dx * scale, y: height / 2 - up * scale };
}
/** Its pad centers, and the point between them, which is on most bodies. */
const targets = new Map(
  Object.values(placements).flatMap((items) =>
    items.map(({ reference, pads }) => {
      const points = pads.map(({ xy_mm: [x, y] }) => [x, -y]);
      const middle = (axis) => {
        const values = points.map((point) => point[axis]);
        return (Math.min(...values) + Math.max(...values)) / 2;
      };
      return [reference, [[middle(0), middle(1)], ...points]];
    }),
  ),
);

const { origin, close } = await serveDist();
const browser = await chromium.launch({
  executablePath:
    process.env.CHROMIUM_PATH ||
    (!existsSync(chromium.executablePath()) && existsSync("/usr/bin/chromium")
      ? "/usr/bin/chromium"
      : undefined),
  args: ["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
});
const errors = [];
async function open(href, options = {}) {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
    reducedMotion: "reduce",
    ...options,
  });
  page.setDefaultTimeout(30000);
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (
      ["error", "warning"].includes(message.type()) &&
      !/GPU stall|GL Driver/.test(message.text())
    )
      errors.push(message.text());
  });
  page.on("request", (request) => {
    if (/^https?:/.test(request.url()) && !request.url().startsWith(origin))
      errors.push("outside request " + request.url());
  });
  await page.goto(origin + href);
  return page;
}
const ready = (page) =>
  page.locator('#assembly[data-stage-phase="ready"]').waitFor();
const settle = (page) =>
  page.evaluate(
    () =>
      new Promise((done) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(done)),
        ),
      ),
  );
const viewport = (page) => page.locator("#assembly .zcd-stage__viewport");
const inspector = (page) => page.locator("#assembly .zcd-stage__inspector");
const button = (page, name) =>
  page.locator("#assembly").getByRole("button", { name, exact: true });

const layer = (page, label) =>
  page.locator("#assembly .zcd-stage__name", { hasText: label }).first();

/** Number of near-white pixels in the middle of the view, clear of every panel. */
async function ink(page) {
  const png = await viewport(page).screenshot();
  return page.evaluate(async (base64) => {
    const image = new Image();
    image.src = "data:image/png;base64," + base64;
    await image.decode();
    const canvas = new OffscreenCanvas(image.width, image.height);
    const context = canvas.getContext("2d");
    context.drawImage(image, 0, 0);
    const { data, width } = context.getImageData(
      0,
      0,
      image.width,
      image.height,
    );
    let white = 0;
    for (let i = 0; i < data.length; i += 4) {
      const x = (i / 4) % width;
      if (x > 270 && x < width - 110)
        white += Math.min(data[i], data[i + 1], data[i + 2]) > 150;
    }
    return white;
  }, png.toString("base64"));
}

const checks = {
  async "scenes, layers and themes"() {
    const page = await open("/docs/assembly/");
    await ready(page);
    assert.equal(
      await page.locator("#assembly .zcd-stage__title").innerText(),
      definition.title,
    );
    assert.match(
      await page
        .locator("#assembly .zcd-stage__row", { hasText: "Components" })
        .first()
        .innerText(),
      /\b59\b/,
    );
    const shots = [];
    for (const { id, label } of definition.scenes) {
      await button(page, label).click();
      assert.equal(
        await button(page, label).getAttribute("aria-pressed"),
        "true",
      );
      await settle(page);
      shots.push((await viewport(page).screenshot()).toString("base64"));
      if (isCapture)
        await page
          .locator("#assembly")
          .screenshot({ path: `/tmp/bus-ui/scene-${id}.png` });
    }
    assert.equal(new Set(shots).size, definition.scenes.length);

    // On a dark backdrop, only ink is this light once the parts are gone.
    await page.emulateMedia({ colorScheme: "dark" });
    await page.locator('html[data-theme="dark"]').waitFor();
    await button(page, "Assembled").click();
    await layer(page, "Components").click();
    for (const [key, label] of [
      ["2", "Front silkscreen"],
      ["3", "Back silkscreen"],
    ]) {
      await viewport(page).focus();
      await page.keyboard.press(key);
      await settle(page);
      const shown = await ink(page);
      await layer(page, label).click();
      await settle(page);
      const hidden = await ink(page);
      assert(shown > hidden + 1000, `${label}: ${shown} ${hidden}`);
    }
    await page.close();
  },

  async "search and selection"() {
    for (const width of [1440, 375]) {
      const page = await open("/docs/assembly/", {
        viewport: { width, height: 812 },
      });
      await ready(page);
      if (!(await page.locator("#assembly .zcd-stage__panel").isVisible()))
        await button(page, "Layers").click();
      await page
        .locator("#assembly")
        .getByPlaceholder("Find a part")
        .fill("Q3");
      await button(page, "Q3 AO4409").click();
      if (width === 375) await button(page, "Layers").click();
      await inspector(page).waitFor();
      assert.match(await inspector(page).innerText(), /^Q3\s+AO4409/);
      assert.equal(
        await inspector(page).getByRole("link").getAttribute("href"),
        "/docs/components/records/c347462/",
      );
      for (const theme of ["light", "dark"]) {
        await page.emulateMedia({ colorScheme: theme });
        await page.locator(`html[data-theme="${theme}"]`).waitFor();
        await settle(page);
        assert(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        );
        if (isCapture)
          await page.screenshot({
            path: `/tmp/bus-ui/viewer-${width}-${theme}.png`,
          });
      }
      await page.close();
    }
  },

  async "a message without WebGL"() {
    const page = await browser.newPage();
    await page.addInitScript(() => {
      HTMLCanvasElement.prototype.getContext = () => null;
    });
    await page.goto(origin + "/docs/assembly/");
    await page.locator('#assembly[data-stage-phase="unavailable"]').waitFor();
    assert.match(
      await page.locator("#assembly .zcd-stage__cover").innerText(),
      /cannot draw 3D/,
    );
    await page.close();
  },
};

/** Open a part's link, close its card, and press where the part must be. */
async function checkLink(ref, width) {
  const href = links.get(ref);
  const page = await open(href, { viewport: { width, height: 812 } });
  await ready(page);
  await inspector(page).waitFor();
  assert((await inspector(page).innerText()).startsWith(ref + "\n"), ref);
  const box = await viewport(page).boundingBox();
  const card = await inspector(page).boundingBox();
  const hasPanel = await page
    .locator("#assembly .zcd-stage__panel")
    .isVisible();
  const inset = hasPanel ? 256 : 0;
  await button(page, "Close").last().click();
  await inspector(page).waitFor({ state: "detached" });
  let found = "";
  for (const target of targets.get(ref)) {
    const at = project(target, href, box, inset);
    const [x, y] = [box.x + at.x, box.y + at.y];
    if (x > card.x && y > card.y) continue;
    await page.mouse.click(x, y);
    if ((await inspector(page).count()) > 0)
      [found] = (await inspector(page).innerText()).split("\n");
    if (found === ref) break;
  }
  assert.equal(found, ref, `${ref} is hidden at ${width} px, behind ${found}`);
  await page.close();
}
/** Refresh the pictures on the overview and ordering pages. */
async function capture() {
  const page = await open("/docs/assembly/", { deviceScaleFactor: 2 });
  await ready(page);
  await button(page, "Close layers").click();
  const { x, y, width, height } = await viewport(page).boundingBox();
  for (const [id, label, top, bottom] of [
    ["assembled", "Assembled", 0.2, 0.78],
    ["exploded", "Exploded", 0.13, 0.87],
  ]) {
    const clip = {
      x: x + 1,
      y: y + height * top,
      width: width - 2,
      height: height * (bottom - top),
    };
    await button(page, label).click();
    await settle(page);
    await page.screenshot({
      path: `doc/public/assets/bus-preview/${id}.png`,
      clip,
    });
  }
  await page.close();
}

// One placement of every package at both widths; every placement with --all-links.
const samples = [
  ...new Map(refs.map((ref) => [definition.parts[ref].href, ref])).values(),
];
const isFull = process.argv.includes("--all-links");
const jobs = [
  ...Object.entries(checks),
  ...(isCapture ? [["capture", capture]] : []),
  ...(isFull ? refs : samples).map((ref) => [
    `link to ${ref}`,
    () => checkLink(ref, 1440),
  ]),
  ...samples.map((ref) => [
    `link to ${ref} on a phone`,
    () => checkLink(ref, 375),
  ]),
].filter(([name]) => name.includes(process.env.ONLY ?? ""));
try {
  const total = jobs.length;
  const failures = [];
  const worker = async () => {
    for (let job = jobs.shift(); job; job = jobs.shift()) {
      const start = Date.now();
      try {
        await job[1]();
      } catch (error) {
        failures.push(`${job[0]}: ${error.message.split("\n", 3).join(" ")}`);
      }
      console.log(job[0], Date.now() - start, "ms");
    }
  };
  await Promise.all([worker(), worker(), worker()]);
  assert.equal(failures.join("\n"), "");
  assert.deepEqual(errors, []);
  console.log(`PASS ${total} checks`);
} finally {
  await browser.close();
  close();
}
