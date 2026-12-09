FROM node:22.14.0-bookworm-slim@sha256:1c18d9ab3af4585870b92e4dbc5cac5a0dc77dd13df1a5905cea89fc720eb05b
WORKDIR /repo
COPY package.json package-lock.json ./
COPY apps/web/package.json apps/web/package.json
COPY packages/shared/package.json packages/shared/package.json
COPY packages/blockchain/package.json packages/blockchain/package.json
RUN npm ci
COPY apps/web/ apps/web/
COPY packages/shared/ packages/shared/
COPY packages/blockchain/chains/ packages/blockchain/chains/
RUN npm run build
ENV GUILDFLOW_API_ORIGIN=http://api:8000
USER node
CMD ["npm", "run", "start", "-w", "@guildflow/web"]
