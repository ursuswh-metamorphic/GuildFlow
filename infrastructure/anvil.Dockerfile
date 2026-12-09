FROM node:22.14.0-bookworm-slim@sha256:1c18d9ab3af4585870b92e4dbc5cac5a0dc77dd13df1a5905cea89fc720eb05b
WORKDIR /tools
RUN npm install --save-exact @foundry-rs/anvil@1.7.1
RUN mkdir /state && chown node:node /state
USER node
ENTRYPOINT ["node", "node_modules/@foundry-rs/anvil/bin.mjs"]
CMD ["--host", "0.0.0.0", "--port", "8545", "--chain-id", "31337", "--block-time", "2", "--quiet"]
