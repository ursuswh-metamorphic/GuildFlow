// Local owner approval flow. Manifest conversion credentials are saved outside Git, never displayed.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { randomBytes, timingSafeEqual } from "node:crypto";
import { spawnSync } from "node:child_process";
const origin = process.argv[2];
if (!/^https:\/\/[a-z0-9-]+\.trycloudflare\.com$/.test(origin ?? ""))
  throw Error("Provide the actual verified HTTPS tunnel origin");
const directory = path.join(process.env.LOCALAPPDATA, "GuildFlow", "secrets");
fs.mkdirSync(directory, { recursive: true });
const who = spawnSync("whoami", ["/user", "/fo", "csv", "/nh"], {
  encoding: "utf8",
});
const sid = who.stdout.match(/S-1-5-[0-9-]+/)?.[0];
if (!sid) throw Error("Windows identity unavailable");
const acl = spawnSync(
  "icacls",
  [
    directory,
    "/inheritance:r",
    "/grant:r",
    "*" + sid + ":(OI)(CI)F",
    "*S-1-5-18:(OI)(CI)F",
  ],
  { stdio: "ignore" },
);
if (acl.status !== 0) throw Error("Private credential-directory ACL failed");
const secrets = path.join(directory, "github.env");
if (fs.existsSync(secrets))
  throw Error(
    "Existing credentials found. Verify/reuse the configured App; no overwrite performed.",
  );
const state = randomBytes(32).toString("hex");
let used = false;
const manifest = {
  name: "guildflow-evidence",
  url: origin,
  public: false,
  description:
    "Read-only synthetic PR evidence for GuildFlow. No code writes, signing or payment authority.",
  hook_attributes: { url: origin + "/api/v1/webhooks/github", active: true },
  redirect_url: "http://127.0.0.1:18081/app-created",
  callback_urls: ["http://localhost:3000/api/v1/integrations/github/callback"],
  default_permissions: { metadata: "read", pull_requests: "read" },
  default_events: ["pull_request"],
  request_oauth_on_install: false,
};
const escape = (s) =>
  s
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
http
  .createServer(async (req, res) => {
    const url = new URL(req.url, "http://127.0.0.1:18081");
    res.setHeader("Cache-Control", "no-store");
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.setHeader("Referrer-Policy", "no-referrer");
    if (req.method !== "GET") {
      res.writeHead(405).end();
      return;
    }
    if (url.pathname === "/") {
      res.setHeader("Content-Type", "text/html; charset=utf-8");
      res.end(
        `<!doctype html><html lang="en"><title>GuildFlow App setup</title><main><h1>Review the read-only GuildFlow App</h1><p>Owner approval required on GitHub. Install only on the private <strong>ursuswh-metamorphic/GuildFlow-Evidence-Demo</strong> repository. Local application/OAuth stays private on localhost; only the signed webhook receiver is tunneled.</p><p><a href="https://github.com/settings/apps" target="_blank" rel="noreferrer">Check your existing Apps first</a>. If guildflow-evidence already exists, close this setup and configure its credentials locally.</p><pre>${escape(JSON.stringify(manifest, null, 2))}</pre><form method="post" action="https://github.com/settings/apps/new?state=${state}"><input type="hidden" name="manifest" value="${escape(JSON.stringify(manifest))}"><button>Review registration on GitHub</button></form></main></html>`,
      );
      return;
    }
    if (url.pathname !== "/app-created") {
      res.writeHead(404).end();
      return;
    }
    const incoming = url.searchParams.get("state") ?? "",
      code = url.searchParams.get("code") ?? "";
    if (
      used ||
      incoming.length !== state.length ||
      !timingSafeEqual(Buffer.from(incoming), Buffer.from(state)) ||
      !/^[A-Za-z0-9_\-]{1,200}$/.test(code)
    ) {
      res.writeHead(400).end("Invalid or consumed registration state.");
      return;
    }
    used = true;
    try {
      const conversion = await fetch(
        `https://api.github.com/app-manifests/${code}/conversions`,
        {
          method: "POST",
          headers: {
            Accept: "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10",
          },
          redirect: "error",
        },
      );
      if (!conversion.ok) throw Error("conversion failed");
      const app = await conversion.json();
      if (
        !app.id ||
        !app.pem ||
        !app.client_id ||
        !app.client_secret ||
        !app.webhook_secret ||
        app.webhook_secret.length < 32 ||
        app.owner?.login?.toLowerCase() !== "ursuswh-metamorphic" ||
        Object.values(app.permissions ?? {}).some(
          (permission) => permission !== "read",
        )
      )
        throw Error("invalid app owner/configuration");
      const values = {
        GUILDFLOW_GITHUB_APP_ID: String(app.id),
        GUILDFLOW_GITHUB_APP_SLUG: app.slug,
        GUILDFLOW_GITHUB_APP_PRIVATE_KEY: app.pem,
        GUILDFLOW_GITHUB_CLIENT_ID: app.client_id,
        GUILDFLOW_GITHUB_CLIENT_SECRET: app.client_secret,
        GUILDFLOW_GITHUB_WEBHOOK_SECRET: app.webhook_secret,
        GUILDFLOW_GITHUB_CALLBACK_URL: manifest.callback_urls[0],
      };
      fs.writeFileSync(
        secrets,
        Object.entries(values)
          .map(([k, v]) => k + "=" + JSON.stringify(v))
          .join("\n") + "\n",
        { flag: "wx", mode: 0o600 },
      );
      const report = {
        kind: "OWNER_APPROVED_GITHUB_APP",
        appId: app.id,
        slug: app.slug,
        owner: app.owner.login,
        permissions: app.permissions,
        webhookURL: manifest.hook_attributes.url,
        callbackURL: manifest.callback_urls[0],
        credentialsSavedOutsideGit: true,
        installationVerified: false,
      };
      fs.mkdirSync("docs/testing", { recursive: true });
      fs.writeFileSync(
        "docs/testing/github-app-public.json",
        JSON.stringify(report, null, 2) + "\n",
      );
      res.setHeader("Content-Type", "text/html; charset=utf-8");
      res.end(
        `<h1>App credentials saved privately</h1><p>No secret is displayed. Install only on GuildFlow-Evidence-Demo.</p><a href="https://github.com/apps/${escape(app.slug)}/installations/new">Review installation on GitHub</a>`,
      );
      console.log(
        JSON.stringify({
          status: "APP_REGISTERED_CREDENTIALS_STORED_PRIVATELY",
          appId: app.id,
          slug: app.slug,
        }),
      );
    } catch {
      res
        .writeHead(503)
        .end(
          "Registration conversion unavailable. No credential values were displayed. Check GitHub App settings locally.",
        );
    }
  })
  .listen(18081, "127.0.0.1", () =>
    console.log(
      "Owner setup ready at http://127.0.0.1:18081. No registration is submitted automatically.",
    ),
  );
