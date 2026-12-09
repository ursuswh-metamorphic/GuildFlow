"use client";
import type { Schema } from "../lib/api";
import { units } from "../lib/api";
import {
  decimalUnits,
  percent,
  tokenUnits,
  percentBps,
} from "../lib/authoring";
export type ShareDraft = { payee: string; amount: string; fallback: string };
export function initialShares(
  project: Schema<"ProjectView">,
  milestone?: Schema<"Milestone">,
): ShareDraft[] {
  return project.parties
    .filter((p) => p.role === "CONTRIBUTOR")
    .map((p) => {
      const share = milestone?.allocations.find(
        (a) => a.payee === p.walletAddress,
      );
      return {
        payee: p.walletAddress,
        amount: decimalUnits(share?.amount || "0"),
        fallback: percent(share?.fallbackPayeeBps || "5000"),
      };
    });
}
export function allocations(rows: ShareDraft[]): Schema<"Allocation">[] {
  const result = rows
    .map((r) => ({
      payee: r.payee,
      amount: tokenUnits(r.amount),
      fallbackPayeeBps: percentBps(r.fallback),
    }))
    .filter((r) => BigInt(r.amount) > 0n)
    .sort((a, b) => a.payee.localeCompare(b.payee));
  if (!result.length)
    throw Error("Allocate a positive share to at least one contributor.");
  return result;
}
export function AllocationEditor({
  rows,
  change,
  locked = false,
  symbol,
}: {
  rows: ShareDraft[];
  change: (rows: ShareDraft[]) => void;
  locked?: boolean;
  symbol: string;
}) {
  let total: string | undefined;
  try {
    total = rows
      .reduce((sum, r) => sum + BigInt(tokenUnits(r.amount)), 0n)
      .toString();
  } catch {
    /* Show validation on review. */
  }
  return (
    <section aria-label="Revenue allocation" className="allocation-editor">
      <h3>Fixed contributor shares</h3>
      <p>
        Allocate exact token amounts. A zero share excludes that contributor
        from this milestone.
      </p>
      {rows.map((r, index) => {
        let award: string | undefined, refund: string | undefined;
        try {
          const n = BigInt(tokenUnits(r.amount));
          const a = (n * BigInt(percentBps(r.fallback))) / 10000n;
          award = units(a.toString());
          refund = units((n - a).toString());
        } catch {
          /* No invented amounts. */
        }
        return (
          <fieldset className="share-row" key={r.payee} disabled={locked}>
            <legend>Contributor {index + 1}</legend>
            <code>{r.payee}</code>
            <div className="form-grid">
              <label className="field">
                Allocation in {symbol}
                <input
                  inputMode="decimal"
                  value={r.amount}
                  required
                  onChange={(e) =>
                    change(
                      rows.map((v, i) =>
                        i === index ? { ...v, amount: e.target.value } : v,
                      ),
                    )
                  }
                />
              </label>
              <label className="field">
                Payee share if resolver times out (%)
                <input
                  inputMode="decimal"
                  value={r.fallback}
                  required
                  onChange={(e) =>
                    change(
                      rows.map((v, i) =>
                        i === index ? { ...v, fallback: e.target.value } : v,
                      ),
                    )
                  }
                />
              </label>
            </div>
            {award !== undefined && (
              <p className="receipt-strip">
                Timeout: {award} to this payee · {refund} to client. The client
                receives any rounding remainder.
              </p>
            )}
          </fieldset>
        );
      })}
      <p role="status">
        Total milestone budget:{" "}
        <strong>
          {total === undefined
            ? "Check allocation amounts"
            : units(total) + " " + symbol}
        </strong>
      </p>
      <p>
        Each tranche is independent. Every fixed party signs these amounts and
        timeout rules before funding.
      </p>
    </section>
  );
}
