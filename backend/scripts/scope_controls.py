"""Offline, authored stress cases for withholding a scripted collective positive."""

import json

from app.intelligence.graph import digest
from app.intelligence.policy import AgentPolicyBoundary
from app.intelligence.schemas import AnalysisOutput
from app.intelligence.scope_review import review_reason
from scripts.evaluate_intelligence import synthetic_context

BILL = "Create invoices. Excluded: send reminders."
MEDIA = "Upload videos. Do not upload captions."
VI = "Tạo hóa đơn. Loại trừ: gửi lời nhắc."
# ID, discussion, signed terms, expected hold. These are visible development probes.
CONTROLS = [
    ("reverse", "Send reminders AND create invoices.", BILL, True),
    ("semicolon", "Create invoices; send reminders.", BILL, True),
    ("vi", "Tạo hóa đơn và gửi lời nhắc.", VI, True),
    ("spacing", "Upload    videos and CAPTIONS.", MEDIA, True),
    ("omitted", "Create invoices. Send reminders.", BILL, True),
    ("list", "Create invoices and send reminders and save drafts.", BILL, True),
    ("ampersand", "Create invoices & send reminders.", BILL, True),
    ("synonym", "Create invoices and dispatch reminders.", BILL, True),
    ("passive", "Upload videos and captions.", "Upload videos. Captions are excluded.", True),
    ("polite", "Please create invoices and send reminders.", BILL, True),
    ("object", "Book tables and chairs.", "Book tables and chairs. Do not book rooms.", False),
    (
        "joint",
        "Pay if signed and verified.",
        "Pay if signed and verified. Do not pay twice.",
        False,
    ),
    ("negated", "Create invoices and do not send reminders.", BILL, False),
    ("vi-negated", "Tạo hóa đơn và không gửi lời nhắc.", VI, False),
    ("different", "Upload videos and thumbnails.", MEDIA + " Upload thumbnails.", False),
    ("similar", "Create invoices and send receipts.", BILL + " Send receipts.", False),
]


def probe(key, request, terms):
    context = synthetic_context(dict(id=key, request=request, signedScope=terms))
    signed, discussion = context["sources"]

    def citation(source):
        text = source["text"]
        return dict(sourceId=source["id"], quote=text, start=0, end=len(text))

    analysis = AnalysisOutput(
        requirements=[
            dict(
                id="R1",
                classification="FUNCTIONAL",
                statement=request,
                citations=[citation(discussion)],
                uncertainties=[],
            )
        ],
        relations=[],
        questions=[],
        scope=dict(
            label="IN_SCOPE",
            explanation="Forced positive control.",
            agreementCitations=[citation(signed)],
            affectedSourceIds=[],
        ),
    )
    AgentPolicyBoundary().analysis(analysis, context)
    return bool(review_reason(analysis, context))


def report():
    rows = [
        dict(caseId=k, expectedHold=hold, held=probe(k, message, terms))
        for k, message, terms, hold in CONTROLS
    ]
    return dict(
        fixtureHash=digest([list(case) for case in CONTROLS]),
        confirmedHolds=sum(r["expectedHold"] and r["held"] for r in rows),
        missed=[r["caseId"] for r in rows if r["expectedHold"] and not r["held"]],
        clean=sum(not r["expectedHold"] and not r["held"] for r in rows),
        falseHolds=[r["caseId"] for r in rows if not r["expectedHold"] and r["held"]],
        observations=rows,
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
