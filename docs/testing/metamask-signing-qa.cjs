// Actual local API/candidate, controlled provider failures. Not real MetaMask evidence.
const fs = require("node:fs"), path = require("node:path"), assert = require("node:assert/strict");
const build=process.env.GUILDFLOW_BUILD||process.argv[2];
assert(build,"Set the pinned dependency copy");
const { chromium } = require(path.join(build, "node_modules/playwright"));
const AxeBuilder = require(path.join(build, "node_modules/@axe-core/playwright")).default;
const live = JSON.parse(fs.readFileSync("docs/testing/aevum-live.json", "utf8"));
const prepared = JSON.parse(fs.readFileSync("docs/testing/metamask-advanced.json", "utf8"));
const mailpitPort=Number(process.env.GUILDFLOW_MAILPIT_HTTP_PORT||process.argv[3]||18025);
assert(Number.isInteger(mailpitPort)&&mailpitPort>0&&mailpitPort<=65535);
const mailpit=`http://127.0.0.1:${mailpitPort}`;
let phase = "launch";
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const context = await browser.newContext();
  let session;
  const scenarios = [];
  const visualChecks = [];
  const pageErrors = [];
  try {
    for (const scenario of ["typed-rejected", "wrong-chain", "bind-rejected", "bind-account-changed"]) {
      phase = scenario + " setup";
      const wrongChain = scenario === "wrong-chain";
      const binding = scenario.startsWith("bind-");
      const page = await context.newPage();
      page.on("pageerror", () => pageErrors.push({scenario}));
      let signaturePosts = 0, typedRequests = 0, personalRequests = 0, accountRequests = 0;
      page.on("request", request => { if (request.method() === "POST" && /\/(signatures|wallets\/verify)$/.test(request.url())) signaturePosts++; });
      await page.exposeFunction("fixtureWallet", ({method,params}) => {
        if (method === "eth_requestAccounts") {
          accountRequests++;
          return [scenario === "bind-account-changed" && accountRequests > 1 ? "0x" + "11".repeat(20) : prepared.browserWallet];
        }
        if (method === "eth_chainId") return wrongChain ? "0x1" : "0xabe5";
        if (method === "eth_signTypedData_v4") {
          typedRequests++;
          const wire=JSON.parse(params[1]);
          assert.equal(wire.types.EIP712Domain.length,4);
          const {hashTypedData}=require(path.join(build,"node_modules/viem"));
          assert.equal(hashTypedData(wire),prepared.typedDigest);
          throw {code:4001};
        }
        if (method === "personal_sign") { personalRequests++; throw {code:4001}; }
        throw Error("Unexpected provider method");
      });
      await page.addInitScript(() => { window.ethereum = { request: args => window.fixtureWallet(args) }; });
      const headers = {Origin:"http://localhost:3000"};
      if (!session) {
      const email = `aevum-contributor-1-lead-${live.runId}@example.com`;
      const requested = await context.request.post("http://localhost:3000/api/v1/auth/login-request", {headers,data:{email}});
      phase = "login-request HTTP " + requested.status();
      assert(requested.ok());
      const inbox = await (await fetch(mailpit+"/api/v1/messages")).json();
      let token;
      for (const row of inbox.messages) {
        if (row.Subject !== "GuildFlow sign-in code" || !row.To.some(a=>a.Address.toLowerCase()===email)) continue;
        const message = await (await fetch(mailpit+"/api/v1/message/"+row.ID)).json();
        token=message.Text.replaceAll("\r\n","\n").match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];
        if(token)break;
      }
      assert(token);
      const login = await context.request.post("http://localhost:3000/api/v1/auth/login-verify",{headers,data:{token}});
      assert(login.ok()); session=await login.json();
      }
      await page.goto("http://localhost:3000");
      phase = scenario + " sign/reject";
      if (binding) {
        await page.locator("nav").getByRole("button",{name:"Settings & integrations",exact:true}).click();
        await page.getByLabel("Network").selectOption("44005");
        await page.getByRole("button",{name:"Request challenge",exact:true}).click();
        await page.getByRole("dialog").getByRole("button",{name:"Sign binding challenge",exact:true}).click();
      } else {
        await page.locator(".project-picker select").selectOption(prepared.projectId);
        await page.locator("nav").getByRole("button",{name:"Agreement center",exact:true}).click();
        await page.getByLabel("I reviewed this exact version, recipients, amounts, dates and fallback.").check();
        await page.getByRole("button",{name:"Sign reviewed agreement",exact:true}).click();
      }
      const expected=wrongChain ? "Switch your wallet to chain 44005 before continuing." : scenario === "bind-account-changed" ? "Wallet account changed. Request a fresh challenge." : "Wallet request rejected. No approval was granted; review before retrying.";
      const surface = binding ? page.getByRole("dialog") : page;
      phase = scenario + " verify error surface";
      await surface.getByText(expected,{exact:false}).waitFor();
      assert.equal(signaturePosts,0);
      assert.equal(typedRequests,scenario === "typed-rejected"?1:0);
      assert.equal(personalRequests,scenario === "bind-rejected"?1:0);
      if (scenario === "bind-rejected") {
        phase = "bind-rejected screenshot";
        for (const width of [1440,768,390]) {
          await page.setViewportSize({width,height:900});
          await page.getByRole("dialog").getByRole("alert").scrollIntoViewIfNeeded();
          const axe = await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21aa"]).analyze();
          assert.deepEqual(axe.violations, []);
          const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
          assert.equal(overflow,false);
          const screenshot = `docs/design/production/wallet-rejection-${width}.png`;
          await page.screenshot({path:screenshot,fullPage:true});
          visualChecks.push({width,axeViolations:0,horizontalOverflow:false,screenshot});
        }
      }
      scenarios.push({scenario,status:"PASS",signaturePosts,typedRequests,personalRequests,errorInsideDialog:binding});
      await page.close();
    }
    assert.deepEqual(pageErrors,[]);
    const report={kind:"CONTROLLED_PROVIDER_REAL_API_BROWSER_TEST",scenarios,visualChecks,pageErrors,actualMetaMask:false,transactionsSent:0};
    fs.writeFileSync("docs/testing/metamask-signing-qa.json",JSON.stringify(report,null,2)+"\n");
    console.log(JSON.stringify(report));
  } finally {
    if (session) await context.request.post("http://localhost:3000/api/v1/auth/logout",{headers:{Origin:"http://localhost:3000","X-CSRF-Token":session.csrfToken}});
    await context.close();
    await browser.close();
  }
})().catch(()=>{console.error("SIGNING_QA_FAILED at "+phase+"; sensitive exception headers suppressed.");process.exitCode=1});
