import test from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import { WebSocketServer } from "ws";
import { createPublicClient, webSocket } from "viem";

test("patched ws remains compatible with viem WebSocket RPC on loopback", async () => {
  const server = new WebSocketServer({ host: "127.0.0.1", port: 0 });
  await once(server, "listening");
  server.on("connection", socket => socket.on("message", bytes => {
    const request = JSON.parse(String(bytes));
    assert.equal(request.method, "eth_chainId");
    socket.send(JSON.stringify({ jsonrpc: "2.0", id: request.id, result: "0xabe5" }));
  }));
  const client = createPublicClient({ transport: webSocket(
    `ws://127.0.0.1:${server.address().port}`, { keepAlive: false, reconnect: false, retryCount: 0 },
  ) });
  try {
    assert.equal(await client.getChainId(), 44005);
  } finally {
    (await client.transport.getRpcClient()).close();
    for (const socket of server.clients) socket.terminate();
    await new Promise(resolve => server.close(resolve));
  }
});
