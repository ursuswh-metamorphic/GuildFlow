// Owner-authorized private synthetic repository only. Credential helper values never leave memory/logs.
import fs from "node:fs";
import { spawnSync } from "node:child_process";
const owner = "ursuswh-metamorphic",
  repository = "GuildFlow-Evidence-Demo";
const credential = spawnSync("git", ["credential", "fill"], {
  encoding: "utf8",
  input: `protocol=https\nhost=github.com\nusername=${owner}\n\n`,
  env: { ...process.env, GIT_TERMINAL_PROMPT: "0", GCM_INTERACTIVE: "Never" },
});
const fields = Object.fromEntries(
  (credential.stdout ?? "")
    .trim()
    .split("\n")
    .map((line) => {
      const at = line.indexOf("=");
      return [line.slice(0, at), line.slice(at + 1).trim()];
    }),
);
if (credential.status !== 0 || !fields.password) {
  console.error("GITHUB_OWNER_AUTHENTICATION_REQUIRED");
  process.exit(1);
}
async function request(method, path, body) {
  const response = await fetch("https://api.github.com" + path, {
    method,
    redirect: "error",
    headers: {
      Authorization: "Bearer " + fields.password,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2026-03-10",
      "Content-Type": "application/json",
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  return { status: response.status, body: await response.json() };
}
try {
  const identity = await request("GET", "/user");
  if (identity.status !== 200 || identity.body.login?.toLowerCase() !== owner)
    throw Error("GITHUB_OWNER_AUTHENTICATION_REQUIRED");
  let result = await request("GET", `/repos/${owner}/${repository}`),
    created = false;
  if (result.status === 404) {
    result = await request("POST", "/user/repos", {
      name: repository,
      private: true,
      auto_init: true,
      description:
        "GuildFlow synthetic pull requests and read-only evidence integration tests. No real credentials or private customer data.",
    });
    created = result.status === 201;
  }
  if (
    ![200, 201].includes(result.status) ||
    result.body.private !== true ||
    result.body.full_name !== `${owner}/${repository}`
  )
    throw Error("PRIVATE_DEMO_REPOSITORY_NOT_VERIFIED_HTTP_" + result.status);
  if (process.argv[2] === "create-pr") {
    const target = "docs/testing/github-demo-pr.json";
    let pull;
    if (fs.existsSync(target)) {
      const previous = JSON.parse(fs.readFileSync(target, "utf8"));
      pull = await request(
        "GET",
        `/repos/${owner}/${repository}/pulls/${previous.number}`,
      );
    } else {
      const base = result.body.default_branch;
      const ref = await request(
        "GET",
        `/repos/${owner}/${repository}/git/ref/heads/${base}`,
      );
      if (ref.status !== 200) throw Error("GITHUB_DEMO_BASE_UNAVAILABLE");
      const branch = "synthetic-evidence-" + Date.now();
      const createdRef = await request(
        "POST",
        `/repos/${owner}/${repository}/git/refs`,
        { ref: "refs/heads/" + branch, sha: ref.body.object.sha },
      );
      if (createdRef.status !== 201) throw Error("GITHUB_DEMO_REF_FAILED");
      const content = Buffer.from(
        "# Synthetic GuildFlow evidence\n\nTest fixture only. Hashes do not establish authorship, quality or acceptance. No credentials or customer data.\n",
      ).toString("base64");
      const commit = await request(
        "PUT",
        `/repos/${owner}/${repository}/contents/synthetic-evidence.md`,
        { branch, message: "test: add synthetic evidence fixture", content },
      );
      if (commit.status !== 201) throw Error("GITHUB_DEMO_COMMIT_FAILED");
      pull = await request("POST", `/repos/${owner}/${repository}/pulls`, {
        base,
        head: branch,
        title: "Synthetic GuildFlow evidence collection test",
        body: "Owner-authorized synthetic integration test. No financial acceptance is implied.",
      });
    }
    if (![200, 201].includes(pull.status))
      throw Error("GITHUB_DEMO_PR_UNAVAILABLE");
    const p = pull.body;
    const evidence = {
      kind: "ACTUAL_SYNTHETIC_GITHUB_PR",
      repository: `${owner}/${repository}`,
      repositoryId: result.body.id,
      number: p.number,
      url: p.html_url,
      authorId: p.user.id,
      headSha: p.head.sha,
      baseSha: p.base.sha,
      note: "Real private synthetic PR. Contributor OAuth mapping/collector provenance is not yet verified.",
    };
    fs.writeFileSync(target, JSON.stringify(evidence, null, 2) + "\n");
    console.log(JSON.stringify(evidence));
    fields.password = undefined;
    process.exit(0);
  }
  const report = {
    kind: "LIVE_GITHUB_PRIVATE_DEMO_REPOSITORY",
    checkedAt: new Date().toISOString(),
    repository: result.body.full_name,
    repositoryId: result.body.id,
    private: true,
    created,
    url: result.body.html_url,
    note: "Repository setup only. App/OAuth installation and actual collection are verified separately.",
  };
  fs.mkdirSync("docs/testing", { recursive: true });
  fs.writeFileSync(
    "docs/testing/github-demo-repository.json",
    JSON.stringify(report, null, 2) + "\n",
  );
  console.log(JSON.stringify(report));
} catch (error) {
  console.error(
    error.message?.startsWith("GITHUB_") ||
      error.message?.startsWith("PRIVATE_")
      ? error.message
      : "GITHUB_SETUP_UNAVAILABLE",
  );
  process.exitCode = 1;
}
