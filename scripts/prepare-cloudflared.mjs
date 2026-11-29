// Official release only; verify GitHub's published SHA-256 before installing outside Git.
import fs from "node:fs";
import path from "node:path";
import { createHash } from "node:crypto";
const response = await fetch(
  "https://api.github.com/repos/cloudflare/cloudflared/releases/latest",
);
if (!response.ok) throw Error("Official release metadata unavailable");
const release = await response.json();
const asset = release.assets.find(
  (a) => a.name === "cloudflared-windows-amd64.exe",
);
if (
  !asset ||
  !/^sha256:[0-9a-f]{64}$/.test(asset.digest) ||
  !/^\d{4}\.\d+\.\d+$/.test(release.tag_name)
)
  throw Error("Release asset lacks a verifiable SHA-256/version");
const target = path.join(
  process.env.LOCALAPPDATA,
  "GuildFlow",
  "tools",
  "cloudflared",
  release.tag_name,
  asset.name,
);
let bytes;
if (fs.existsSync(target)) bytes = fs.readFileSync(target);
else {
  const download = await fetch(asset.browser_download_url, {
    redirect: "follow",
  });
  if (!download.ok) throw Error("Official download failed");
  bytes = Buffer.from(await download.arrayBuffer());
}
const digest = createHash("sha256").update(bytes).digest("hex");
if ("sha256:" + digest !== asset.digest)
  throw Error("Cloudflared SHA-256 mismatch");
fs.mkdirSync(path.dirname(target), { recursive: true });
if (!fs.existsSync(target)) fs.writeFileSync(target, bytes, { flag: "wx" });
const report = {
  kind: "VERIFIED_OFFICIAL_CLOUDFLARED",
  version: release.tag_name,
  sha256: digest,
  source: asset.browser_download_url,
  note: "Tool prepared outside Git. No tunnel started by this command.",
};
fs.mkdirSync("docs/testing", { recursive: true });
fs.writeFileSync(
  "docs/testing/cloudflared-tool.json",
  JSON.stringify(report, null, 2) + "\n",
);
console.log(JSON.stringify({ ...report, localExecutable: target }));
