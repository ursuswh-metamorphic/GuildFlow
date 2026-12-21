import { chromium, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

// Browser-only authentication projection. No email, key or wallet leaves this context.
const browser = await chromium.launch({channel:process.env.CI ? undefined : "chrome"});
try {
  for (const width of [1440,1024,768,430,390,360,320]) {
    const context = await browser.newContext({ viewport:{width,height:900}, reducedMotion:"reduce" });
    const page = await context.newPage();
    page.setDefaultTimeout(6000);
    const capture = async (state) => {
      if(!process.env.GF_VISUAL24) return;
      await page.screenshot({path:"docs/design/redesign-v2.4/states/"+state+"-"+width+".png"});
    };
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    let release;
    const pending = new Promise(resolve => { release = resolve });
    let attempts = 0;
    await page.route("**/api/v1/**", async route => {
      const request = route.request();
      const path = new URL(request.url()).pathname.split("/").pop();
      if(path==="me") {
        await pending;
        return route.fulfill({status:401,json:{}});
      }
      if(path==="login-request" && request.method()==="POST")
        return route.fulfill({json:{status:"sent"}});
      if(path==="login-verify" && request.method()==="POST") {
        if(!attempts++)return route.fulfill({status:403,json:{message:"Synthetic token expired"}});
        return route.fulfill({json:{user:{id:"example",displayName:"Lin",email:"lin@example.com"},wallets:[],csrfToken:"synthetic"}});
      }
      if(path==="projects")return route.fulfill({json:{items:[{id:"unavailable",name:"Access removed"}]}});
      if(request.method()!=="GET")errors.push("Unexpected write to "+path);
      if(request.url().includes("/projects/unavailable"))
        return route.fulfill({status:403,json:{message:"Synthetic project access denied"}});
      return route.fulfill({json:{items:[]}});
    });
    await page.goto("http://127.0.0.1:3197",{waitUntil:"domcontentloaded"});
    await expect(page.getByRole("status")).toContainText("Checking your session");
    await capture("loading");
    release();
    await page.getByRole("link",{name:/Sign in with email/}).click();
    await page.getByLabel("Email address").fill("lin@example.com");
    await page.getByRole("button",{name:"Send link"}).press("Enter");
    await expect(page.getByText(/Check your inbox/)).toBeVisible();
    const token=page.getByLabel("One-time token from your email");
    await token.fill("synthetic-invalid");
    await token.press("Enter");
    await expect(page.locator("p[role=alert]")).toContainText("Synthetic token expired");
    await capture("expired");
    await token.fill("synthetic-retry");
    await token.press("Enter");
    await expect(page.getByText("Set up your workspace")).toBeVisible();
    await capture("empty");
    await page.locator(".project-picker select").selectOption("unavailable");
    await expect(page.locator("p[role=alert]")).toContainText("Synthetic project access denied");
    await expect(page.getByRole("button",{name:"Review acceptance"})).toHaveCount(0);
    await expect(page.locator(".balance")).toHaveCount(0);
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    await capture("denied");
    const audit=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
    expect(audit.violations.map(item=>item.id)).toEqual([]);
    expect(errors).toEqual([]);
    console.log(width,"session, email, retry, empty workspace, denied project passed");
    await context.close();
  }
} finally {
  await browser.close();
}
