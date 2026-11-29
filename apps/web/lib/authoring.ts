import type { Schema } from "./api";

const UINT256 = (1n << 256n) - 1n;
export function tokenUnits(value: string): string {
  if (!/^(0|[1-9]\d*)(\.\d{1,6})?$/.test(value))
    throw Error(
      "Enter an amount with at most six decimal places, without commas or exponents.",
    );
  const [whole, fraction = ""] = value.split(".");
  const result = BigInt(whole) * 1000000n + BigInt(fraction.padEnd(6, "0"));
  if (result > UINT256) throw Error("Amount exceeds the contract limit.");
  return result.toString();
}
export function percentBps(value: string): string {
  if (!/^(0|[1-9]\d*)(\.\d{1,2})?$/.test(value))
    throw Error(
      "Enter a percentage from 0 to 100 with at most two decimal places.",
    );
  const [whole, fraction = ""] = value.split(".");
  const result = BigInt(whole) * 100n + BigInt(fraction.padEnd(2, "0"));
  if (result > 10000n) throw Error("Timeout percentage cannot exceed 100%.");
  return result.toString();
}
export function decimalUnits(value: string): string {
  const n = BigInt(value);
  return `${n / 1000000n}.${(n % 1000000n).toString().padStart(6, "0")}`;
}
export function percent(value: string): string {
  const n = BigInt(value);
  return `${n / 100n}.${(n % 100n).toString().padStart(2, "0")}`;
}
export function localTime(value: string): string {
  const date = new Date(Number(value) * 1000);
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16);
}
export function unixTime(value: string): string {
  const n = new Date(value).getTime();
  if (!Number.isFinite(n) || n <= Date.now())
    throw Error("Choose a deadline in the future.");
  return Math.floor(n / 1000).toString();
}
export function duration(value: string, unit: string, maximum: number): string {
  if (!/^[1-9]\d*$/.test(value) || !["1", "60", "3600", "86400"].includes(unit))
    throw Error("Use a positive whole-number duration.");
  const result = BigInt(value) * BigInt(unit);
  if (result > BigInt(maximum))
    throw Error(`Duration exceeds ${maximum / 86400} days.`);
  return result.toString();
}
export function milestoneSet(
  active: Schema<"AgreementManifest"> | undefined,
  drafts: Schema<"MilestoneView">[],
  funded: Set<string>,
): Schema<"Milestone">[] {
  const result = new Map(active?.milestones.map((m) => [m.milestoneId, m]));
  for (const draft of [...drafts].sort((a, b) => a.revision - b.revision))
    if (!funded.has(draft.milestone.milestoneId))
      result.set(draft.milestone.milestoneId, draft.milestone);
  return [...result.values()].sort((a, b) =>
    a.milestoneId.localeCompare(b.milestoneId),
  );
}
