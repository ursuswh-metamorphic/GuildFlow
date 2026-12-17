"""Deterministic application regressions. No external provider or project."""

from copy import deepcopy

import pytest
from test_intelligence import FixtureProvider

from app.intelligence.service import run_analysis
from scripts.evaluate_intelligence import synthetic_context


def example():
    return synthetic_context(
        dict(
            id="scope-review",
            request="Create invoices and send reminders.",
            signedScope="Create invoices. Excluded: send reminders.",
        )
    )


class Mixed(FixtureProvider):
    def __init__(self, context, statements):
        super().__init__()
        self.calls = []
        self.context = context
        self.statements = statements

    def complete(self, task, data, schema):
        self.calls.append(task)
        if task == "extract":
            result = super().complete(task, data, schema)
            raw = result.model_dump()
            raw["scope"]["label"] = "IN_SCOPE"
            sample = raw["requirements"].pop()
            for i, (text, index) in enumerate(self.statements, 1):
                src = self.context["sources"][index]
                raw["requirements"].append(
                    {
                        **sample,
                        "id": f"R{i}",
                        "statement": text,
                        "citations": [
                            dict(
                                sourceId=src["id"], start=0, end=len(src["text"]), quote=src["text"]
                            )
                        ],
                    }
                )
            return schema.model_validate(raw)
        if task == "ground":
            assert "scope" not in data["candidates"]
            return schema(
                assessments=[
                    dict(
                        requirementId=f"R{i}",
                        status="SUPPORTED",
                        explanation="Source-only scripted verdict.",
                    )
                    for i in range(len(self.statements), 0, -1)
                ]
            )
        if task == "how":
            return schema(message="Review independently.", questions=[], options=[], proposal=None)
        return super().complete(task, data, schema)


@pytest.mark.parametrize(
    "statements",
    [
        [("Create invoices", 0)],
        [("Create invoices", 0), ("send reminders", 1)],
        [("Create invoices and send reminders.", 1)],
        [("Create invoices", 1), ("send reminders", 1)],
        [("Create invoices", 1)],
    ],
)
def test_dont_compose_on_unattributed_or_mixed_positive(statements):
    context = example()
    original = deepcopy(context)
    provider = Mixed(context, statements)
    checkpoint = {}
    result = run_analysis(context, provider, checkpoint=checkpoint.update)
    assert "how" not in provider.calls
    assert result["when"]["decision"] == "NO_INTERVENTION" and result["mediation"] is None
    assert result["analysis"]["scope"]["label"] == "AMBIGUOUS"
    assert result["analysis"] == checkpoint["analysis"]
    assert result["humanReviewRequired"] and not result["acceptedObligations"]
    assert context == original


@pytest.mark.parametrize(
    "message,terms",
    [
        ("Book tables and chairs.", "Book tables and chairs."),
        ("Pay if signed and verified.", "Pay if signed and verified."),
        ("Create invoices and send reminders.", "Create invoices. Send reminders."),
        ("Create invoices.", "Create invoices. Excluded: send reminders."),
    ],
)
def test_keep_reviewable_non_mixed_input(message, terms):
    ctx = synthetic_context(dict(id="control", request=message, signedScope=terms))
    provider = Mixed(ctx, [(message, 1)])
    result = run_analysis(ctx, provider)
    assert result["analysis"]["scope"]["label"] == "IN_SCOPE"
    assert result["mediation"] and provider.calls == ["extract", "ground", "when", "how"]


@pytest.mark.parametrize(
    "request_text,signed",
    [
        ("Xuất CSV và xuất PDF.", "Xuất CSV. Không được xuất PDF."),
        ("Send reminders and create invoices.", "Create invoices. Excluded: send reminders."),
        ("Send reminders.", "Excluded: send reminders."),
        ("Grant guest access.", "Do not grant guest access."),
        ("Upload videos and captions.", "Upload videos. Excluded: upload captions."),
    ],
)
def test_current_signed_limit_is_checked_even_when_model_omits_it(request_text, signed):
    ctx = synthetic_context(
        dict(id="review", request=request_text, signedScope="General delivery.")
    )
    ctx["sources"].append(dict(ctx["sources"][0], id="other", text=signed))
    provider = Mixed(ctx, [(request_text, 1)])
    result = run_analysis(ctx, provider)
    assert provider.calls == ["extract", "ground"]
    assert result["when"]["decision"] == "NO_INTERVENTION"
    assert result["analysis"]["scope"]["label"] == "AMBIGUOUS"


@pytest.mark.parametrize(
    "trust,version", [("SIGNED", "0"), ("PROJECT_RECORD", "1"), ("USER_STATEMENT", "1")]
)
def test_untrusted_or_inactive_clauses_cannot_veto_legitimate_request(trust, version):
    ctx = synthetic_context(
        dict(id="review", request="Create invoices.", signedScope="Create invoices.")
    )
    ctx["sources"].append(
        dict(
            ctx["sources"][0],
            id="old",
            text="Do not create invoices.",
            trust=trust,
            version=version,
        )
    )
    provider = Mixed(ctx, [("Create invoices", 1)])
    assert run_analysis(ctx, provider)["mediation"]


def test_stale_scope_reference_and_no_request_never_enable_composition():
    ctx = example()
    ctx["sources"][0]["version"] = "0"
    provider = Mixed(ctx, [("Create invoices", 1)])
    assert "another version" in run_analysis(ctx, provider)["when"]["explanation"]
    assert provider.calls == ["extract", "ground"]
    provider = Mixed(example(), [])
    assert run_analysis(example(), provider)["analysis"]["scope"]["label"] == "AMBIGUOUS"


def test_warning_survives_hold_on_merged_exclusion():
    class Negative(Mixed):
        def complete(self, task, data, schema):
            value = super().complete(task, data, schema)
            if task == "extract":
                value.scope.label = "OUT_OF_SCOPE"
            return value

    ctx = example()
    provider = Negative(ctx, [(ctx["sources"][1]["text"], 1)])
    result = run_analysis(ctx, provider)
    assert result["analysis"]["scope"]["label"] == "OUT_OF_SCOPE"
    assert result["mediation"] is None
    assert result["when"]["decision"] == "NO_INTERVENTION"


@pytest.mark.parametrize("status", ["CONTRADICTED", "AMBIGUOUS", "INSUFFICIENT"])
def test_one_supported_action_cannot_clear_a_second_ungrounded_action(status):
    class Partial(Mixed):
        def complete(self, task, data, schema):
            value = super().complete(task, data, schema)
            if task == "ground":
                value.assessments[0].status = status
            return value

    ctx = synthetic_context(
        dict(
            id="partial",
            request="Create invoices and send receipts.",
            signedScope="Create invoices. Send receipts.",
        )
    )
    provider = Partial(ctx, [("Create invoices", 1), ("send receipts", 1)])
    checkpoint = {}
    result = run_analysis(ctx, provider, checkpoint=checkpoint.update)
    assert provider.calls == ["extract", "ground"]
    assert checkpoint["analysis"]["scope"]["label"] == "IN_SCOPE"
    assert result["analysis"]["scope"]["label"] == "AMBIGUOUS"
    assert result["when"]["decision"] == "NO_INTERVENTION" and result["mediation"] is None
    assert result["grounding"]["assessments"][0]["status"] == status
