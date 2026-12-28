import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  existsSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  writeFileSync,
} from "node:fs";
import { resolve } from "node:path";
import { chromium } from "playwright";
import { serveDist } from "./serve-dist.mjs";

const base = "/";
const out = process.env.BUS_UI_OUTPUT || "/tmp/bus-ui";
mkdirSync(out, { recursive: true });
const report = {
  sha: execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8" }).trim(),
  routes: [],
  downloads: {},
  errors: [],
};
const { origin, close } = await serveDist();
const url = origin + base;
const sha = (data) => createHash("sha256").update(data).digest("hex");
const routes = {
  landing: ["", "zudo-bus"],
  project: ["docs/overview/introduction/", "untested prototype"],
  assembly: ["docs/assembly/", "Interactive 3D assembly"],
  catalog: ["docs/components/catalog/", "C4749189"],
  connector: ["docs/components/records/c4749189/", "DW254P-2X8-L0"],
  q3: ["docs/components/records/c347462/", "AO4409"],
  ordering: ["docs/build/ordering/", "70 µm"],
  budget: ["docs/verification/power-budget/", "PD15"],
  bench: ["docs/verification/bench-acceptance/", "PD15"],
  earlier: ["docs/overview/earlier-revisions/", "Use r7 for any new order"],
  casefit: ["docs/verification/case-fit/", "226.4"],
};
let browser;
try {
  browser = await chromium.launch({
    executablePath:
      process.env.CHROMIUM_PATH ||
      (!existsSync(chromium.executablePath()) && existsSync("/usr/bin/chromium")
        ? "/usr/bin/chromium"
        : undefined),
    args: ["--enable-unsafe-swiftshader"],
  });
  const page = await browser.newPage({
    locale: "en-US",
    reducedMotion: "reduce",
  });
  page.setDefaultTimeout(8000);
  page.on("response", (r) => {
    if (r.status() >= 400) report.errors.push([r.status(), r.url()]);
  });
  page.on("request", (req) => {
    if (req.url().startsWith(origin + "/") && !req.url().startsWith(url))
      report.errors.push(["outside base", req.url()]);
  });
  page.on("pageerror", (e) => report.errors.push([page.url(), e.message]));
  for (const [id, [path, expected]] of Object.entries(routes)) {
    console.log("Checking", id);
    const response = await page.goto(url + path);
    assert(response.ok(), path);
    const hash = sha(await response.body());
    await page.locator("h1:visible").first().waitFor();
    await page.evaluate(() => document.fonts.ready);
    assert(
      (await page.locator("body").innerText()).includes(expected),
      id + " missing " + expected,
    );
    if (["project", "ordering"].includes(id)) {
      await page
        .locator('main a[href$="/docs/assembly/"]:visible')
        .first()
        .waitFor();
      await page
        .locator('img[src$="/assets/bus-preview/assembled.png"]')
        .first()
        .evaluate((img) => {
          img.scrollIntoView();
          return img.decode();
        });
      await page.evaluate(() => scrollTo(0, 0));
    }
    for (const width of id === "project"
      ? [375, 767, 768, 1023, 1024, 1440]
      : [375, 1440]) {
      await page.setViewportSize({ width, height: width === 375 ? 812 : 900 });
      const colors = [];
      for (const theme of ["light", "dark"]) {
        await page.emulateMedia({ colorScheme: theme });
        await page.waitForFunction(
          (t) => document.documentElement.dataset.theme === t,
          theme,
        );
        await page.evaluate(
          () =>
            new Promise((r) =>
              requestAnimationFrame(() => requestAnimationFrame(() => r())),
            ),
        );
        const state = await page.evaluate(() => {
          const root = document.documentElement;
          const h = [...document.querySelectorAll("h1")].find(
            (x) => x.getClientRects().length,
          );
          return {
            heading: h.innerText,
            pack: root.dataset.themePack,
            lang: root.lang,
            overflow: root.scrollWidth - root.clientWidth,
            color: getComputedStyle(h).color,
            font: parseFloat(getComputedStyle(h).fontSize),
            bounds: h.getBoundingClientRect().toJSON(),
          };
        });
        const file = [id, width, theme].join("-") + ".png";
        report.routes.push({ path, hash, file, ...state });
        colors.push(state.color);
        await page.screenshot({
          path: out + "/" + file,
          animations: "disabled",
        });
        assert.equal(state.pack, "graphite");
        assert.equal(state.lang, "en");
        assert(
          state.font >= 16 &&
            state.bounds.width > 0 &&
            state.bounds.right <= width + 1,
          file + " heading",
        );
        assert(state.overflow <= 1, file + " overflow " + state.overflow);
      }
      assert.notEqual(...colors);
    }
  }
  await page.goto(url);
  const nav = page
    .locator('header a[href$="/docs/components"]:visible')
    .first();
  await nav.click();
  await page.waitForURL(/\/docs\/components\/?$/);
  await page.goBack();
  await page.waitForURL(url);
  for (const width of [1440, 375]) {
    await page.setViewportSize({ width, height: 812 });
    if (width === 375) {
      const menu = page.getByRole("button", {
        name: "Open sidebar",
        exact: true,
      });
      await menu.click();
      await page
        .getByRole("button", { name: "Close sidebar", exact: true })
        .first()
        .click();
    }
    const search = page.locator("[data-open-search]:visible").first();
    await search.focus();
    await page.keyboard.press("Enter");
    const input = page.locator("[data-search-input]:visible");
    await input.waitFor();
    assert(await input.evaluate((el) => el === document.activeElement));
    await input.fill("C4749189");
    const result = page
      .locator('[data-search-results] a[href*="/records/c4749189"]')
      .first();
    await result.waitFor();
    await page.screenshot({ path: out + "/search-" + width + ".png" });
    await result.click();
    await page.waitForURL(/\/records\/c4749189/);
    await page.goto(url);
  }
  for (const width of [1440, 375]) {
    await page.setViewportSize({ width, height: 812 });
    for (const section of [
      "overview",
      "build",
      "design",
      "how-to",
      "verification",
      "components",
      "assembly",
    ]) {
      await page.goto(url + "docs/" + section + "/");
      if (width === 375)
        await page
          .getByRole("button", { name: "Open sidebar", exact: true })
          .click();
      const links = page.locator('aside a[href^="/docs/"]:visible');
      await links.first().waitFor();
      const paths = await links.evaluateAll((all) =>
        all.map((a) => a.pathname + "/"),
      );
      assert(
        paths.every((path) => path.startsWith("/docs/" + section + "/")),
        width + " " + section + " sidebar shows " + paths,
      );
    }
  }
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(url + routes.ordering[0]);
  const history = page.waitForResponse((r) =>
    r.url().includes("/doc-history/"),
  );
  await page.locator("[data-doc-history-trigger]").click();
  const revisions = await history;
  assert(revisions.ok(), revisions.url());
  assert(Array.isArray((await revisions.json()).entries));
  await page.getByRole("button", { name: "Close history panel" }).click();
  await page.goto(url + routes.q3[0]);
  const part = page.locator('a[href*="stage-assembly=selected:Q3;"]').first();
  assert.equal(
    await page.locator('svg[aria-label^="Q3 pad centers"] circle').count(),
    8,
  );
  await part.click();
  await page
    .locator(".zcd-stage__inspector", { hasText: "AO4409" })
    .waitFor({ timeout: 30000 });
  await page.goBack();
  await page.waitForURL(/records\/c347462/);
  const orders = readdirSync("doc/public/orders", {
    recursive: true,
    withFileTypes: true,
  })
    .filter((e) => e.isFile())
    .map((e) =>
      resolve(e.parentPath, e.name).slice(resolve("doc/public").length + 1),
    );
  for (const path of [
    ...orders,
    "models/zudo-bus.glb",
    "models/zudo-bus.stage.json",
  ]) {
    const r = await page.request.get(url + path);
    assert(r.ok(), path);
    const hash = sha(await r.body());
    assert.equal(hash, sha(readFileSync("doc/public/" + path)), path);
    report.downloads[path] = hash;
  }
  for (const file of [
    "bom.csv",
    "cpl.csv",
    "zudo-bus-gerbers.zip",
    "zudo-bus-order-2026-12-25-r7b.zip",
  ])
    assert(report.downloads["orders/2026-12-25-r7b/" + file], file);
  assert.deepEqual(report.errors, []);
  console.log(
    "Passed",
    report.routes.length,
    "states and",
    Object.keys(report.downloads).length,
    "downloads",
  );
} finally {
  writeFileSync(out + "/report.json", JSON.stringify(report, null, 2));
  await browser?.close();
  close();
}
