// Run from any directory. Requires Playwright and Chrome, or PLAYWRIGHT_CHROMIUM_EXECUTABLE.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const http = require("node:http");
const { chromium } = require(process.env.GUILDFLOW_PLAYWRIGHT || "playwright");
const root = path.resolve(__dirname, "../prototypes");
const types = {
  ".js": "application/javascript",
  ".css": "text/css",
  ".ttf": "font/ttf",
  ".html": "text/html",
};
const server = http.createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const file = path.resolve(
    root,
    "." +
      (url.pathname === "/" ? "/index.html" : decodeURIComponent(url.pathname)),
  );
  if (
    !file.startsWith(root + path.sep) ||
    !fs.existsSync(file) ||
    !fs.statSync(file).isFile()
  )
    return res.writeHead(404).end();
  res.writeHead(200, {
    "content-type": types[path.extname(file)] || "application/octet-stream",
  });
  fs.createReadStream(file).pipe(res);
});
(async () => {
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const base = "http://127.0.0.1:" + server.address().port;
  const browser = await chromium.launch(
    process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE
      ? { executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE }
      : { channel: "chrome" },
  );
  const page = await browser.newPage({ reducedMotion: "reduce" });
  const contrast = [],
    issues = [],
    overflow = [],
    pass = process.argv[2] || "final";
  const out = process.env.GUILDFLOW_QA_OUT || path.join(__dirname, "screens");
  fs.mkdirSync(out, { recursive: true });
  let captured = 0,
    stateChecks = 0;
  page.on("pageerror", (e) => issues.push(e.message));
  page.on("request", (r) => {
    if (!r.url().startsWith(base + "/"))
      issues.push("Unexpected external request");
  });
  const select = (id, value) => page.locator("#" + id).selectOption(value);
  const click = (cmd) =>
    page
      .locator('[data-do="' + cmd + '"]:visible')
      .first()
      .click();
  const read = () => page.locator("main").innerText();
  async function shot(id) {
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({
      path: path.join(out, id + ".jpg"),
      type: "jpeg",
      quality: 83,
      animations: "disabled",
    });
    captured++;
  }
  try {
    for (const dir of ["studio", "ledger", "assembly"]) {
      for (const [w, h] of [
        [1440, 900],
        [768, 1024],
        [390, 844],
      ]) {
        await page.setViewportSize({ width: w, height: h });
        await page.goto(base + "/?concept=" + dir);
        for (const s of [
          "workspace",
          "landing",
          "project",
          "agreement",
          "evidence",
          "escrow",
          "client",
          "dispute",
          "mood",
        ]) {
          await select("screen", s);
          await page.evaluate(() => document.fonts.ready);
          assert.equal(await page.locator("h1").count(), 1);
          const dx = await page.evaluate(
            () => document.documentElement.scrollWidth - innerWidth,
          );
          if (dx > 1) overflow.push([dir, s, w, dx]);
          if (w === 1440) {
            const samples = await page.evaluate(() => {
              const lum = (rgb) => {
                const c = rgb
                  .slice(0, 3)
                  .map((n) => n / 255)
                  .map((v) =>
                    v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4,
                  );
                return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
              };
              const rgb = (s) => s.match(/[\d.]+/g)?.map(Number) || [];
              return [
                ...document.querySelectorAll(
                  'main .kicker,main .primary,.mast .sim,main .cover-copy p,main .amount small, nav [aria-current="page"]',
                ),
              ]
                .filter((e) => e.getClientRects().length)
                .map((el) => {
                  let bg = [255, 255, 255];
                  for (let p = el; p; p = p.parentElement) {
                    const col = rgb(getComputedStyle(p).backgroundColor);
                    if (col.length === 3 || col[3] === 1) {
                      bg = col;
                      break;
                    }
                  }
                  const a = lum(rgb(getComputedStyle(el).color)),
                    b = lum(bg);
                  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
                });
            });
            contrast.push(...samples);
          }
          if (pass === "final" || s === "workspace")
            await shot(dir + "-" + s + "-" + w);
        }
        for (const state of ["loading", "empty", "error"]) {
          await select("screen", "escrow");
          await select("condition", state);
          assert.equal(await page.locator("main .primary").count(), 1);
          if (pass === "final" && w === 390)
            await shot(dir + "-" + state + "-" + w);
          await click("ready");
          assert.equal(await page.locator("#condition").inputValue(), "ready");
          stateChecks++;
        }
        if (w === 390) {
          await click("menu");
          await page.locator('nav [data-go="evidence"]').click();
          assert.equal(await page.locator("#screen").inputValue(), "evidence");
        }
      }
      await page.setViewportSize({ width: 1440, height: 900 });
      await page.goto(base + "/?concept=" + dir);
      await select("screen", "landing");
      await click("setup:0");
      for (let step = 1; step <= 4; step++) await click("setup:" + step);
      await click("enter");
      await select("role-picker", "jules");
      assert.match(await read(), /Your next steps/i);
      await select("role-picker", "rowan");
      assert.match(await read(), /Client inbox/i);
      await select("role-picker", "inez");
      assert.match(await read(), /Assigned case/i);
      assert.equal(await page.locator("nav a").count(), 2);
      await select("screen", "project");
      await click("projectTab:People");
      assert.match(await read(), /Inez Cole/);
      await select("screen", "agreement");
      await click("version:Proposed v2");
      await click("vote");
      assert.match(await read(), /2 of 2/);
      await select("screen", "evidence");
      await click("evidenceFilter:Recorded");
      assert.equal(await page.locator(".record").count(), 2);
      const trigger = page.locator('[data-do="record:EV-18"]');
      await trigger.focus();
      await page.keyboard.press("Enter");
      assert.equal(await page.locator("dialog[open]").count(), 1);
      if (pass === "final") await shot(dir + "-evidence-detail-1440");
      await page.keyboard.press("Escape");
      assert(await trigger.evaluate((el) => document.activeElement === el));
      await select("screen", "client");
      await click("accept");
      await click("yesAccept");
      await select("screen", "escrow");
      assert.equal(await page.locator('[data-do="claim"]').count(), 0);
      await click("advance");
      await click("claim");
      if (pass === "final") await shot(dir + "-payment-confirmation-1440");
      await click("yesClaim");
      assert.match(await read(), /Simulation receipt/);
      await select("screen", "dispute");
      await click("award");
      await page.locator("#award").fill("1801");
      assert(await page.locator('[data-do="yesAward"]').isDisabled());
      await page.locator("#award").fill("1200");
      await click("yesAward");
      await click("split");
      await click("yesSplit");
      await select("screen", "escrow");
      assert.match(await read(), /4,200\.000000/);
      assert.match(await read(), /600\.000000/);
      await page.locator("#reset").click();
      assert.match(await read(), /Submitted/);
    }
    console.log(
      JSON.stringify({
        pass,
        captured,
        stateChecks,
        issues,
        overflow,
        contrastSamples: contrast.length,
        minContrast: Math.min(...contrast),
      }),
    );
    assert.deepEqual(issues, []);
    assert.deepEqual(overflow, []);
    assert(Math.min(...contrast) >= 4.5, "Sampled text contrast");
  } finally {
    await browser.close();
    await new Promise((r) => server.close(r));
  }
})().catch((e) => {
  console.error(e);
  server.close();
  process.exitCode = 1;
});
