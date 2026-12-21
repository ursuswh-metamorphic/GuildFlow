import { chromium, expect } from "@playwright/test";
import { createInterface } from "node:readline";
import AxeBuilder from "@axe-core/playwright";
import assert from "node:assert/strict";

// One FIFO transport to the isolated pytest session. Keep browser diagnostics off stdout.
const replies = createInterface({ input: process.stdin })[Symbol.asyncIterator]();
const browser = await chromium.launch({channel: process.env.CI ? undefined : "chrome"});
try {
  const context = await browser.newContext({ viewport: {width: 1440, height: 960} });
  const page = await context.newPage();
  page.setDefaultTimeout(8000);
  const failures = [];
  page.on("pageerror", error => failures.push(error.message));
  await page.route("**/api/v1/**", async route => {
    const request = route.request();
    const url = new URL(request.url());
    const reply = replies.next();
    console.log(JSON.stringify({path: url.pathname + url.search, method: request.method(),
      csrf: request.headers()["x-csrf-token"] || "", key:request.headers()["idempotency-key"],contentType:request.headers()["content-type"],body: request.postData()}));
    const response = JSON.parse((await reply).value);
    await route.fulfill({...response, contentType: "application/json"});
  });
  await page.goto("http://127.0.0.1:3197");
  await page.locator(".project-picker select").selectOption({index: 1});
  await page.getByRole("button", {name: "Agreement intelligence"}).click();
  await page.locator(".intelligence-discussion select").first().selectOption({index: 1});
  await expect(page.getByRole("button", {name: "Analyze scope and impacts"})).toBeDisabled();
  await page.getByText("Source 1: Discussion event 1",{exact:true}).click();
  const citation=page.locator("details").filter({hasText:"Source 1: Discussion event 1"}).last();
  await citation.getByRole("button",{name:"Read captured source"}).click();
  await expect(citation.locator("blockquote")).toHaveCount(2);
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
  async function inspect(screen) {
    for(const width of [1440,1024,768,430,390,360,320]){
      await page.setViewportSize({width,height:width===390?844:900});
      await page.evaluate(()=>window.scrollTo(0,0));
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),screen+" overflow "+width);
      await page.screenshot({path:(process.env.GF_PHASE?(process.env.GF_VISUAL24 ? "docs/design/redesign-v2.4/regression/screenshots/" : process.env.GF_VISUAL23 ?"docs/design/redesign-v2.3/regression/screenshots/":"docs/design/redesign-v2.2/screenshots/")+process.env.GF_PHASE+"/":"test-results/")+screen+"-"+width+".png",fullPage:false});
      const audit=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
      for (const violation of audit.violations)
        failures.push([screen,width,violation.id,violation.nodes[0].target]);
    }
    await page.setViewportSize({width:1440,height:960});
  }
  await page.setViewportSize({width:1440,height:960});
  await inspect("memory");
  await page.getByRole("button",{name:"Activity",exact:true}).click();
  await expect(page.getByText("Please check the access rules.",{exact:true})).toBeVisible();
  await inspect("activity");
  await page.getByLabel("Search activity and records").fill("access rules");
  await page.getByRole("button",{name:"Apply filters"}).press("Enter");
  await expect(page.getByText("Open record")).toHaveCount(2);
  await page.getByLabel("Activity type").selectOption("DISCUSSION");
  await page.getByRole("button",{name:"Apply filters"}).press("Enter");
  await expect(page.getByText("Open record")).toHaveCount(1);
  await page.getByText("Open record").press("Enter");
  await expect(page.getByText("Original record",{exact:true})).toBeVisible();
  await page.getByRole("button",{name:"Notifications",exact:true}).click();
  await expect(page.getByRole("button",{name:"Mark read",exact:true})).toHaveCount(2);
  await inspect("inbox");
  await page.getByRole("button",{name:"Mark read",exact:true}).first().click();
  await expect(page.getByRole("button",{name:"Mark read",exact:true})).toHaveCount(1);
  await page.getByRole("button",{name:/Mark this page read/}).click();
  await expect(page.getByRole("button",{name:"Mark read",exact:true})).toHaveCount(0);
  for(const [screen,label] of [
    ["settings","Settings & integrations"],["work","Project & milestones"], ["agreement","Agreement center"],
    ["evidence","Evidence center"], ["dispute","Resolution file"],
    ["escrow","Escrow ledger"], ["dashboard","Workspace"],
  ]) {
    await page.getByRole("navigation").getByRole("button",{name:label,exact:true}).click();
    await expect(page.locator("#main h1").first()).toBeVisible();
    if (screen==="work") {
      await page.getByText("Review access rules · TODO",{exact:true}).click();
      await page.getByRole("button",{name:"Task history"}).click();
      await expect(page.getByRole("link",{name:"Revision 1",exact:true})).toBeVisible();
    }
    await inspect(screen);
  }
  await page.getByRole("navigation",{name:"Workspace"}).getByRole("button",{name:"Evidence center"}).click();
  await page.locator('input[name="summary"]').first().fill("Synthetic browser delivery");
  await page.locator('input[type="file"]').first().setInputFiles({name:"review.txt",mimeType:"text/plain",buffer:Buffer.from("Synthetic delivery for browser QA")});
  await page.getByRole("button",{name:"Record evidence",exact:true}).click();
  await expect(page.getByText("Synthetic browser delivery",{exact:true}).first()).toBeVisible();
  assert.deepEqual(failures, []);
} finally {
  await browser.close();
  process.stdin.destroy();
}
