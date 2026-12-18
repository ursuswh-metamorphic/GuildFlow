import { chromium, expect } from "@playwright/test";
import { createInterface } from "node:readline";
import assert from "node:assert/strict";

// One FIFO transport to the isolated pytest session. Keep browser diagnostics off stdout.
const replies = createInterface({ input: process.stdin })[Symbol.asyncIterator]();
const browser = await chromium.launch({channel: process.env.CI ? undefined : "chrome"});
try {
  const page = await browser.newPage({ viewport: {width: 1440, height: 960} });
  page.setDefaultTimeout(8000);
  const failures = [];
  page.on("pageerror", error => failures.push(error.message));
  await page.route("**/api/v1/**", async route => {
    const request = route.request();
    const url = new URL(request.url());
    const reply = replies.next();
    console.log(JSON.stringify({path: url.pathname + url.search, method: request.method(),
      csrf: request.headers()["x-csrf-token"] || "", body: request.postData()}));
    const response = JSON.parse((await reply).value);
    await route.fulfill({...response, contentType: "application/json"});
  });
  await page.goto("http://127.0.0.1:3197");
  await page.locator(".project-picker select").selectOption({index: 1});
  await page.getByRole("button", {name: "Agreement intelligence"}).click();
  await page.locator(".intelligence-discussion select").first().selectOption({index: 1});
  await expect(page.getByRole("button", {name: "Analyze scope and impacts"})).toBeDisabled();
  await page.getByText("Record a human review", {exact: true}).click();
  await page.locator("form:has(option[value=CORRECT]) select[name=decision]").selectOption("CORRECT");
  await page.locator("form:has(option[value=CORRECT]) textarea[name=reason]").fill("Limit the export to public fields.");
  await page.getByRole("button", {name: "Record review", exact:true}).click();
  const history = page.getByRole("list", {name: "Authenticated project discussion"});
  await expect(history).toContainText("CORRECT / R1");
  for (const width of [1440, 390]) {
    await page.setViewportSize({width, height: 900});
    await history.scrollIntoViewIfNeeded();
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.screenshot({path: "test-results/memory-" + width + ".png"});
  }
  await page.locator("select[name=reference]").selectOption("REQUEST_COMPLETION");
  await page.locator("textarea[name=message]").fill("Please check outstanding obligations.");
  await page.getByRole("button", {name: "Post to discussion"}).click();
  await expect(history).toContainText("Please check outstanding obligations.");
  assert.deepEqual(failures, []);
} finally {
  await browser.close();
  process.stdin.destroy();
}
