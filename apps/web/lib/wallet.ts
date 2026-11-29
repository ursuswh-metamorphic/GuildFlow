import canonicalize from "canonicalize";
import { StandardMerkleTree } from "@openzeppelin/merkle-tree";
import {
  encodeAbiParameters,
  hashTypedData,
  keccak256,
  stringToHex,
  type Hex,
  type Address,
} from "viem";
import type { Schema } from "./api";
type Provider = {
  request(args: { method: string; params?: unknown[] }): Promise<unknown>;
};
declare global {
  interface Window {
    ethereum?: Provider;
  }
}
export function provider() {
  if (!window.ethereum)
    throw Error("Install or enable an EIP-1193 wallet to continue.");
  return window.ethereum;
}
export async function account(chainId?: number) {
  const p = provider();
  const accounts = (await p.request({
    method: "eth_requestAccounts",
  })) as string[];
  const chain = Number(
    BigInt((await p.request({ method: "eth_chainId" })) as string),
  );
  if (chainId !== undefined && chain !== chainId)
    throw Error(
      "Switch your wallet to chain " + chainId + " before continuing.",
    );
  if (!accounts[0]) throw Error("Select a wallet account.");
  return accounts[0].toLowerCase();
}
export function verifyAgreement(
  a: Schema<"AgreementView">,
  project: Schema<"ProjectView">,
) {
  const m = a.manifest;
  if (
    m.chainId !== String(project.chainId) ||
    m.registry !== project.registry ||
    m.escrow !== project.escrow ||
    m.projectId !== project.chainProjectId
  )
    throw Error("Agreement deployment differs from this project.");
  if (
    canonicalize(m) !== a.canonicalManifest ||
    keccak256(stringToHex(a.canonicalManifest)) !== a.manifestHash
  )
    throw Error("Manifest integrity check failed.");
  const parties = keccak256(
    encodeAbiParameters(
      [{ type: "address" }, { type: "address[]" }, { type: "address" }],
      [m.client as Address, m.contributors as Address[], m.resolver as Address],
    ),
  );
  const types = [
    "bytes32",
    "uint256",
    "bytes32",
    "address",
    "uint256",
    "uint64",
    "uint32",
    "uint32",
    "uint32",
    "address[]",
    "uint256[]",
    "uint16[]",
  ];
  const values = m.milestones.map((t) => [
    m.projectId,
    m.version,
    t.milestoneId,
    t.token,
    t.budget,
    t.submissionDeadline,
    t.reviewSeconds,
    t.challengeSeconds,
    t.resolutionSeconds,
    t.allocations.map((x) => x.payee),
    t.allocations.map((x) => x.amount),
    t.allocations.map((x) => x.fallbackPayeeBps),
  ]);
  const root = StandardMerkleTree.of(values, types).root;
  const expected = {
    domain: {
      name: "GuildFlow Agreement",
      version: "1",
      chainId: project.chainId,
      verifyingContract: m.registry as Address,
    },
    primaryType: "Agreement" as const,
    types: {
      Agreement: [
        { name: "projectId", type: "bytes32" },
        { name: "version", type: "uint256" },
        { name: "prevHash", type: "bytes32" },
        { name: "manifestHash", type: "bytes32" },
        { name: "termsRoot", type: "bytes32" },
        { name: "partiesHash", type: "bytes32" },
        { name: "signDeadline", type: "uint256" },
      ],
    },
    message: {
      projectId: m.projectId,
      version: m.version,
      prevHash: m.prevHash,
      manifestHash: a.manifestHash,
      termsRoot: root,
      partiesHash: parties,
      signDeadline: m.signDeadline,
    },
  };
  if (
    root !== a.termsRoot ||
    parties !== a.partiesHash ||
    hashTypedData(expected) !== a.typedDigest ||
    canonicalize(expected) !== canonicalize(a.typedData)
  )
    throw Error("The typed signing data differs from the readable agreement.");
  return expected;
}
export async function sendTransaction(tx: Schema<"WalletTransaction">) {
  const from = await account(tx.chainId);
  if (from !== tx.expectedFrom)
    throw Error("Select the fixed transaction sender " + tx.expectedFrom);
  if (tx.value !== "0") throw Error("Unexpected native-token transfer.");
  if (
    tx.chainId !== 31337 &&
    !window.confirm(
      "Broadcast on Aevum Testnet? Review the prepared transaction and approve this public-chain broadcast.",
    )
  )
    throw Error("Broadcast cancelled.");
  return (await provider().request({
    method: "eth_sendTransaction",
    params: [{ from, to: tx.to, data: tx.data, value: "0x0" }],
  })) as Hex;
}

export function verifyEvidenceIntegrity(batch: Schema<"BatchView">) {
  for (const item of batch.records) {
    const r = item.record;
    if (
      r.projectId !== batch.projectId ||
      r.milestoneId !== batch.milestoneId ||
      r.contributor !== batch.contributor
    )
      throw Error("Evidence scope mismatch.");
    const canonical = canonicalize(r);
    if (
      !canonical ||
      canonical !== item.canonicalRecord ||
      keccak256(stringToHex(canonical)) !== item.recordHash ||
      r.contentHash !== item.contentHash
    )
      throw Error("Evidence commitment differs from the record.");
    if (
      item.leaf !== keccak256(keccak256(item.recordHash as Hex)) ||
      !StandardMerkleTree.verify(
        batch.root,
        ["bytes32"],
        [item.recordHash],
        item.proof,
      )
    )
      throw Error("Evidence inclusion proof failed.");
  }
  if (!batch.records.length) throw Error("The batch contains no records.");
  return true;
}
