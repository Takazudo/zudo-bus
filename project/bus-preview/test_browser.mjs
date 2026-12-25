import assert from "node:assert/strict";
import { chromium } from "playwright";
import { existsSync, readFileSync } from "node:fs";
const url = new URL(
  "../../doc/public/assets/bus-preview/bus-3d.html",
  import.meta.url,
);
const browser = await chromium.launch({
  executablePath:
    process.env.CHROMIUM_PATH ||
    (!existsSync(chromium.executablePath()) && existsSync("/usr/bin/chromium")
      ? "/usr/bin/chromium"
      : undefined),
  args: ["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
});
try {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
    offline: true,
  });
  const errors = [];
  const fixture = process.argv.includes("--fixture");
  const address = fixture
    ? "https://preview.invalid/assets/bus-preview/bus-3d.html"
    : url.href;
  if (fixture)
    await page.route(address + "**", (route) =>
      route.fulfill({ contentType: "text/html", body: readFileSync(url) }),
    );
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("request", (req) => {
    if (req.url().split("?")[0] !== address && /^https?:/.test(req.url()))
      errors.push(req.url());
  });
  await page.goto(address);
  await page.waitForFunction(() => window.__preview);
  assert.equal(await page.evaluate(() => window.__preview.error), undefined);
  async function capture(name) {
    if (process.argv.includes("--capture"))
      await page.screenshot({ path: new URL(name + ".png", url).pathname });
  }
  await capture("assembled");
  await page.click("[data-mode=exploded]");
  await capture("exploded");
  const data = JSON.parse(await page.textContent("#preview-data"));
  assert((await page.textContent("#product-subtitle")).includes(data.revision));
  const geometry = await page.evaluate(() => {
    const { bodies, copper, silkscreen, models } = window.__preview;
    return [
      bodies.position.z,
      models.size,
      models.get("P7").position.x,
      ...copper.children.map((m) => m.position.z),
      ...silkscreen.children.map((m) => m.position.z),
    ];
  });
  assert.deepEqual(
    geometry.map((n) => +n.toFixed(3)),
    [
      30,
      data.parts.length,
      data.parts.find((p) => p.ref === "P7").x,
      0.006,
      -data.thickness - 0.006,
      0.012,
      -data.thickness - 0.012,
    ].map((n) => +n.toFixed(3)),
  );
  for (const view of ["front", "side", "back", "overview"]) {
    await page.click("[data-view=" + view + "]");
    assert(
      await page.evaluate(() => {
        const { camera, board } = window.__preview;
        const v = board.position.clone(),
          positions = board.geometry.attributes.position;
        for (let i = 0; i < positions.count; i += 3) {
          v.fromBufferAttribute(positions, i)
            .applyMatrix4(board.matrixWorld)
            .project(camera);
          if (Math.max(Math.abs(v.x), Math.abs(v.y), Math.abs(v.z)) >= 1)
            return false;
        }
        return true;
      }),
    );
  }
  await page.click("[data-mode=xray]");
  assert(
    await page.evaluate(() => window.__preview.board.material.opacity < 1),
  );
  for (const [toggle, object] of [
    ["components", "bodies"],
    ["copper", "copper"],
    ["silkscreen", "silkscreen"],
  ]) {
    await page.uncheck("#" + toggle + "-toggle");
    assert.equal(
      await page.evaluate((k) => window.__preview[k].visible, object),
      false,
    );
  }
  await page.click("#reset");
  // With bodies and copper hidden, toggling by keyboard must add white ink to both faces.
  const ink = async () => {
    const png = await page.locator("#viewport canvas").screenshot();
    return page.evaluate(async (base64) => {
      const image = new Image();
      image.src = "data:image/png;base64," + base64;
      await image.decode();
      const canvas = new OffscreenCanvas(image.width, image.height),
        context = canvas.getContext("2d");
      context.drawImage(image, 0, 0);
      const { data } = context.getImageData(0, 0, image.width, image.height);
      let white = 0;
      for (let i = 0; i < data.length; i += 4)
        if (Math.min(data[i], data[i + 1], data[i + 2]) > 200) white += 1;
      return white;
    }, png.toString("base64"));
  };
  await page.uncheck("#components-toggle");
  await page.uncheck("#copper-toggle");
  for (const view of ["front", "back"]) {
    await page.click("[data-view=" + view + "]");
    if (process.argv.includes("--capture"))
      await page.screenshot({ path: "/tmp/bus-silk-" + view + ".png" });
    const shown = await ink();
    await page.focus("#silkscreen-toggle");
    await page.keyboard.press("Space");
    const hidden = await ink();
    assert(shown > hidden + 100, view + " silkscreen: " + shown + " " + hidden);
    await page.keyboard.press("Space");
  }
  await page.click("#reset");
  assert(await page.evaluate(() => window.__preview.silkscreen.visible));
  for (const width of [1051, 1050, 761, 760, 375]) {
    await page.setViewportSize({ width, height: 812 });
    if (width === 375 && process.argv.includes("--capture"))
      await page.screenshot({ path: "/tmp/bus-mobile.png" });
    if (width <= 760) await page.click("#controls-toggle");
    await page.fill("#part-search", "Q3");
    await page.locator("#search-results button").first().click();
    assert.equal(await page.textContent("#part-ref"), "Q3");
    assert(
      (await page.getAttribute("#part-source", "href")).endsWith("/c347462/"),
    );
    assert(
      await page.evaluate(
        () =>
          document.activeElement.id === "focus-part" &&
          document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await page.click("#focus-part");
    await page.keyboard.press("Escape");
    await page.click("#reset");
  }
  await page.goto("about:blank");
  await page.goBack();
  await page.waitForFunction(() => window.__preview?.ready);
  await page.goto(address + "?ref=J101");
  await page.waitForFunction(
    () => document.querySelector("#part-ref").textContent === "J101",
  );
  assert(await page.evaluate(() => window.__preview.camera.zoom > 1));
  assert(
    (await page.getAttribute("#part-source", "href")).endsWith("/c4749189/"),
  );
  for (const height of [500, 501]) {
    await page.setViewportSize({ width: 900, height });
    await page.waitForFunction(
      () =>
        document.querySelector("canvas").clientWidth === 330 &&
        window.__preview.camera.zoom > 1,
    );
    assert(
      await page.evaluate(() => {
        const bounds = (id) =>
          document.getElementById(id).getBoundingClientRect();
        return (
          bounds("viewport").right < bounds("details").left &&
          bounds("focus-part").bottom < bounds("details").bottom
        );
      }),
    );
  }
  const damaged = await browser.newPage({ offline: true });
  await damaged.setContent(
    readFileSync(url, "utf8").replace(
      '"name":"C0805_',
      '"name":"missing_C0805_',
    ),
  );
  await damaged.waitForFunction(() => window.__preview?.error);
  assert.match(
    await damaged.textContent("#loading-message"),
    /Missing package model/,
  );
  await damaged.close();
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = () => null;
  });
  await page.reload();
  await page.waitForFunction(() => window.__preview?.error);
  assert.match(await page.textContent("#loading-message"), /WebGL2/);
  assert.deepEqual(errors, []);
  console.log(
    "PASS offline assembly, modes, camera framing, registration, silkscreen, visibility, search, focus, history, WebGL2 fallback",
  );
} finally {
  await browser.close();
}
