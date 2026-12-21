// Run from the repo root with the production web build on 127.0.0.1:3197.
import { chromium, expect } from "@playwright/test";
import { writeFileSync } from "node:fs";

const origin = "http://127.0.0.1:3197";
const labels = ["Paid", "Pending", "Disputed", "Refunded"];
// Amounts in token base units. Expected CSS weights are independently tabulated
// parts per million, rounded down. They are not amounts or pixel widths.
const cases = [
  { name: "mixed", budget: "1627791", outstanding: "302348",
    amounts: ["1234567", "202345", "100003", "90876"], grow: [758430, 124306, 61434, 55827] },
  { name: "thirds", budget: "3", outstanding: "2",
    amounts: ["1", "2", "0", "0"], grow: [333333, 666666, 0, 0] },
  { name: "dispute and refund", budget: "222221", outstanding: "123456",
    amounts: ["0", "0", "123456", "98765"], grow: [0, 0, 555555, 444444] },
  { name: "one micro", budget: "1", outstanding: "1",
    amounts: ["0", "1", "0", "0"], grow: [0, 1000000, 0, 0] },
  { name: "above Number.MAX_SAFE_INTEGER", budget: "9007199254740994", outstanding: "1",
    amounts: ["9007199254740993", "0", "1", "0"], grow: [999999, 0, 0, 0] },
  { name: "zero", budget: "0", outstanding: "0", amounts: ["0", "0", "0", "0"],
    message: "No funded balance in this snapshot." },
  { name: "sum mismatch", budget: "4", outstanding: "2", amounts: ["1", "2", "0", "0"] },
  { name: "held exceeds outstanding", budget: "3", outstanding: "2", amounts: ["1", "0", "3", "0"] },
];

// Read-only subset of the visual24 synthetic CLIENT routes.
const id = "11111111-1111-4111-8111-111111111111";
const addr = n => "0x" + String(n).repeat(40);
const parties = ["CLIENT", "CONTRIBUTOR", "RESOLVER"].map((role, i) =>
  ({ role, userId: "u" + i, walletAddress: addr(i + 1) }));
const project = { id, name: "Northstar launch - Synthetic", status: "ACTIVE", chainId: 44005,
  token: "0x456569838f1d43009a91eba4263147afd7233483", leadUserId: "u1", activeVersion: "2", parties };

function fixtures({ budget, outstanding, amounts }) {
  const [paid, , , refunded] = amounts;
  const summary = { budget, outstanding, paid, refunded };
  const tranches = amounts.map((amount, i) => ({
    amount, payee: addr(i + 4), state: ["SETTLED", "SUBMITTED", "DISPUTED", "SETTLED"][i],
    paid: i === 0 ? paid : "0", refunded: i === 3 ? refunded : "0",
    disputedAt: i === 2 ? "1800000000" : "0", reasonHash: "0x01", fallbackPayeeBps: 5000,
  })).filter(t => t.amount !== "0");
  const milestoneId = "M1";
  const milestone = { milestoneId, title: "Delivery", version: "2", client: addr(1), ...summary,
    tranches, reviewSeconds: "3600", resolutionSeconds: "3600", challengeSeconds: "60" };
  return {
    me: { user: { id: "u0", email: "synthetic@example.com", displayName: "Lin" }, wallets: [], csrfToken: "synthetic" },
    projects: { items: [project] }, [id]: project,
    settlement: { chainId: project.chainId, token: project.token, escrow: addr(8),
      blockHash: "0x" + "8".repeat(64), confirmedBlock: "81", summary, milestones: tranches.length ? [milestone] : [] },
    disputes: { items: tranches.filter(t => t.state === "DISPUTED").map(tranche => ({ milestoneId, tranche })) },
    sync: { status: "CURRENT", confirmedThrough: "81", missingManifestVersions: [], reorgCount: 0 },
    "execution-reviews": [], assessments: [], witnesses: [], "evidence-matrix": { rows: [] },
    intelligence: { events: [], issues: [], analyses: [], providerConfigured: false, nextSequence: 1 },
  };
}

function token(value) {
  const digits = value.padStart(7, "0");
  return digits.slice(0, -6).replace(/\B(?=(\d{3})+(?!\d))/g, ",") + "." + digits.slice(-6) + " tUSD8";
}

async function check(panel, sample) {
  for (const [selector, value] of [[".balance", sample.outstanding], [".funded-total", sample.budget]]) {
    const amount = panel.locator(selector + " strong");
    await expect(amount).toBeVisible();
    await expect(amount).toHaveText(token(value));
  }
  const bar = panel.locator(".strata");
  const legend = panel.locator(".keyline");
  if (!sample.grow) {
    const message = sample.message ? panel.getByText(sample.message, { exact: true }) : panel.getByRole("alert");
    await expect(message).toBeVisible();
    await expect(message).toHaveText(sample.message ?? "Allocation breakdown unavailable. Refresh to reconcile.");
    await expect(panel.locator(".strata, .keyline")).toHaveCount(0);
    return message.innerText();
  }
  await expect(bar).toBeVisible();
  await expect(legend.locator(":scope > span")).toHaveCount(4);
  const amounts = sample.amounts.map(token);
  for (const [i, label] of labels.entries()) {
    const row = legend.locator(":scope > span").nth(i);
    await expect(row).toHaveText(label + amounts[i]);
    await expect(row.locator("strong")).toBeVisible();
  }
  await expect(panel.locator(".subtotal-note"))
    .toHaveCount(sample.amounts[2] === "0" ? 0 : 1);
  if(sample.amounts[2] !== "0") await expect(panel.locator(".subtotal-note")).toHaveText("Outstanding includes " + amounts[2] + " disputed.");
  const { width, slices } = await bar.evaluate(el => ({
    width: el.getBoundingClientRect().width,
    slices: Array.from(el.children, child => ({
      source: child.style.flexGrow, computed: getComputedStyle(child).flexGrow,
      width: child.getBoundingClientRect().width,
    })),
  }));
  expect(slices.map(s => Number.parseFloat(s.source))).toEqual(sample.grow);
  expect(slices.map(s => Number(s.computed))).toEqual(sample.grow);
  const sum = sample.grow.reduce((a, b) => a + b);
  slices.forEach((s, i) => {
    if (sample.amounts[i] === "0") expect(s.width).toBe(0);
    expect(Math.abs(s.width - width * sample.grow[i] / sum)).toBeLessThan(0.1);
  });
  return amounts.join(" | ") + "   grow=" + sample.grow.join("/") + "   px=" + slices.map(s => s.width).join("/");
}

const browser = await chromium.launch({ channel: process.env.CI ? undefined : "chrome" });
const log = [
  "node scripts/ledger24.mjs",
  origin + " | Chromium " + browser.version() + " | synthetic API routes only",
  labels.join(" | ") + "   grow = CSS flex-grow (floor to ppm), px = measured widths",
  "A positive amount below 1 ppm has zero CSS weight. The exact value remains in the legend.",
];
let passed = 0;
try {
  for (const sample of cases) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, serviceWorkers: "block" });
    const data = fixtures(sample);
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    page.setDefaultTimeout(9000);
    await page.route("**/*", route => {
      const request = route.request();
      const { origin: host, pathname } = new URL(request.url());
      if (host !== origin || request.method() !== "GET") {
        errors.push(request.method() + " request blocked");
        return route.abort();
      }
      if (!pathname.startsWith("/api/v1/")) return route.continue();
      return route.fulfill({ json: data[pathname.split("/").pop()] ?? { items: [] } });
    });
    try {
      await page.goto(origin);
      await page.locator(".project-picker select").selectOption(id);
      await page.locator(".sync-state").waitFor();
      log.push(sample.name + " / dashboard 1440   " + await check(page.locator(".statement"), sample));
      await page.getByRole("navigation", { name: "Workspace" }).getByRole("button", { name: "Escrow ledger" }).click();
      await page.setViewportSize({ width: 390, height: 844 });
      log.push(sample.name + " / escrow 390   " + await check(page.locator(".reconciled"), sample));
      expect(errors).toEqual([]);
      passed++;
    } catch (error) {
      console.error(sample.name, error, errors);
      log.push("FAIL " + sample.name);
      process.exitCode = 1;
    } finally {
      await page.close();
    }
  }
} finally {
  await browser.close();
  log.push(passed + "/" + cases.length + " scenarios passed on both surfaces.");
  console.log(log.join("\n"));
  writeFileSync("docs/design/redesign-v2.4/ledger-test.txt", log.join("\n") + "\n");
}
