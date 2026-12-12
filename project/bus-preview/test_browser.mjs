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
  await page.check("#cover-toggle");
  await capture("cover");
  await page.click("[data-mode=exploded]");
  await capture("exploded");
  const geometry = await page.evaluate(() => {
    const { cover, bodies, copper, models } = window.__preview;
    const tab = models.get("P3").children[0];
    tab.geometry.computeBoundingBox();
    return [
      cover.position.x,
      bodies.position.z,
      models.size,
      tab.geometry.boundingBox.max.z + tab.position.z,
      ...copper.children.map((m) => m.position.z),
    ];
  });
  assert.deepEqual(
    geometry.map((n) => +n.toFixed(3)),
    [30, 30, 49, 8.89, 0.006, -1.606],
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
    ["cover", "cover"],
  ]) {
    await page.uncheck("#" + toggle + "-toggle");
    assert.equal(
      await page.evaluate((k) => window.__preview[k].visible, object),
      false,
    );
  }
  await page.click("#reset");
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
    "PASS offline assembly, modes, camera framing, registration, visibility, search, focus, history, WebGL2 fallback",
  );
} finally {
  await browser.close();
}
