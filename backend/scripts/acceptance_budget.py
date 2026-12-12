"""Private, conservative operation ledger. Reservations survive ambiguous failures."""

import json
import os
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

PHASE_LIMITS = {"stage1": 2, "stage2": 3, "project": 4, "diagnostics": 3}


class BudgetError(RuntimeError):
    pass


class AcceptanceBudget:
    limit = 12
    phase_limits = PHASE_LIMITS
    schema = "guildflow-final-acceptance-budget-1"
    authorization = (
        "Owner explicitly approved 12 additional Free Plan requests "
        "and named project payload, 2026-12-09"
    )

    def __init__(self, path: Path):
        self.path = path
        self.lock = path.with_suffix(".lock")

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        state = {
            "schema": self.schema,
            "limit": self.limit,
            "phaseLimits": self.phase_limits,
            "authorizedPaidSpendUSD": 0,
            "authorization": self.authorization,
            "createdAt": datetime.now(UTC).isoformat(),
            "reservations": [],
        }
        with self.path.open("x", encoding="utf-8") as output:
            json.dump(state, output, indent=2)

    @contextmanager
    def locked(self):
        try:
            handle = os.open(self.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            raise BudgetError("BUDGET_BUSY; inspect operation before retrying") from None
        try:
            yield
        finally:
            os.close(handle)
            self.lock.unlink()

    def read(self):
        state = json.loads(self.path.read_text(encoding="utf-8"))
        if (
            state["limit"] != self.limit
            or state["phaseLimits"] != self.phase_limits
            or state["schema"] != self.schema
        ):
            raise BudgetError("BUDGET_CONFIGURATION_CHANGED")
        return state

    def write(self, state):
        temporary = self.path.with_name(self.path.name + "." + uuid4().hex + ".tmp")
        temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self.path)

    def reserve(self, phase, purpose, count=1):
        if phase not in self.phase_limits or type(count) is not int or count < 1:
            raise BudgetError("INVALID_RESERVATION")
        with self.locked():
            state = self.read()
            rows = state["reservations"]
            if (
                sum(r["reserved"] for r in rows) + count > self.limit
                or sum(r["reserved"] for r in rows if r["phase"] == phase) + count
                > self.phase_limits[phase]
            ):
                raise BudgetError("APPROVED_ALLOWANCE_EXHAUSTED")
            identity = str(uuid4())
            rows.append(
                {
                    "id": identity,
                    "phase": phase,
                    "purpose": purpose,
                    "reserved": count,
                    "status": "RESERVED_UNCERTAIN",
                    "createdAt": datetime.now(UTC).isoformat(),
                }
            )
            self.write(state)
            return identity

    def finish(self, identity, actual_requests, status, trace):
        with self.locked():
            state = self.read()
            row = next(r for r in state["reservations"] if r["id"] == identity)
            if row["status"] != "RESERVED_UNCERTAIN":
                raise BudgetError("RESERVATION_ALREADY_RECORDED")
            if type(actual_requests) is not int or not 0 <= actual_requests <= row["reserved"]:
                raise BudgetError("RESERVATION_COUNT_MISMATCH")
            row.update(actualRequests=actual_requests, status=status, trace=trace)
            # Never reclaim unused/ambiguous slots automatically.
            self.write(state)


def private_root():
    return Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/ai/final-release-acceptance-20261209"


class ProjectFollowupBudget(AcceptanceBudget):
    limit = 4
    phase_limits = {"project": 4}
    schema = "guildflow-final-project-followup-1"
    authorization = (
        "Owner explicitly approved one additional project job, at most four Free Plan requests, "
        "US$0 paid, same project data scope; no daily-quota bypass, 2026-12-10 ICT"
    )


class ProductAcceptanceBudget(ProjectFollowupBudget):
    schema = "guildflow-product-acceptance-20261212"
    authorization = (
        "Explicit owner approval is required for one new product acceptance job, "
        "at most four Groq Free requests, US$0 paid; same named project/data/provider/model. "
        "This command flag attests that approval; no old reservation is recycled."
    )
