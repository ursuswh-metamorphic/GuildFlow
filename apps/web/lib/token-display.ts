import aevum from "../../../packages/blockchain/chains/aevum.json";

export function tokenLabel(project?: { chainId: number; token?: string | null } | null) {
  if (!project?.token) return "token units";
  if (project.chainId === aevum.chainId && project.token.toLowerCase() === aevum.token.address)
    return aevum.token.symbol;
  if (project.chainId === 31337) return "MOCK";
  return "token units";
}
