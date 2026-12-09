FROM node:22.14.0-bookworm-slim@sha256:1c18d9ab3af4585870b92e4dbc5cac5a0dc77dd13df1a5905cea89fc720eb05b
WORKDIR /repo
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates && rm -rf /var/lib/apt/lists/*
COPY package.json package-lock.json ./
COPY apps/web/package.json apps/web/package.json
COPY packages/shared/package.json packages/shared/package.json
COPY packages/blockchain/package.json packages/blockchain/package.json
RUN npm ci
COPY contracts/ contracts/
COPY scripts/foundry.mjs scripts/deploy-local-registry.mjs scripts/release-deploy.mjs scripts/
RUN node scripts/foundry.mjs forge build --root contracts
# Init owns only the isolated demo configuration volume; application remains uid 10001.
CMD ["node", "scripts/release-deploy.mjs"]
