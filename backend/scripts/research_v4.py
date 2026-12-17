"""Offline only. No credentials, model, database or wallet. Synthetic controls only."""

import hashlib
import json
import re
import time
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import httpx

from app.intelligence.alignment import assess_alignment
from app.intelligence.graph import digest, impact_paths
from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation
from app.intelligence.provider import PROMPT_VERSION, ProviderUnavailable, StructuredProvider
from app.intelligence.service import run_analysis
from scripts.evaluate_intelligence import synthetic_context

DATA = Path(__file__).resolve().parents[2] / "docs/research/cases-v4.json"
FROZEN = "c27996eb60d15b551204679923071d715cffa3e68d4a0d3b3faee8dcc0eecf5e"
SCOPE = "agreement:synthetic:scope"
EVENT = "event:synthetic:request"
STORED = "STORED_PROJECT_LINK"


def fixtures():
    raw = DATA.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != FROZEN:
        raise ValueError("Freeze a new dataset version")
    return json.loads(raw)


def normalize(text):
    return text.strip(" .").casefold()


def atoms(source, signed, split):
    """Narrow literal probe. No semantic or legal entailment claim."""
    clauses = [normalize(c) for c in signed["text"].split(".") if normalize(c)]
    pattern = r"(?i)\s+and\s+|;\s*" if split else r"(?!)"
    start = 0
    for match in [*re.finditer(pattern, source["text"]), None]:
        end = match.start() if match else len(source["text"])
        quote = source["text"][start:end]
        text = normalize(quote)
        refs = []
        for prefix, label in [
            ("", "IN_SCOPE"),
            ("do not ", "CONFLICTING"),
            ("excluded: ", "OUT_OF_SCOPE"),
        ]:
            if prefix + text in clauses:
                refs.append(label)
        uncertain = bool(re.search(r"\b(better|faster)\b", text))
        label = (
            "AMBIGUOUS"
            if uncertain or len(refs) > 1
            else refs[0]
            if refs
            else "INSUFFICIENT_INFORMATION"
        )
        yield dict(
            id=digest([source["id"], source["version"], source["text"], start, end]),
            source=source["id"],
            start=start,
            end=end,
            quote=quote,
            statement=text,
            constraints=[],
            stakeholders=[],
            grounding="EXACT_TEXT_ONLY",
            signedRefs=[signed["id"]] if refs else [],
            scope=label,
            ambiguous=label == "AMBIGUOUS",
            conflict="CONFLICTING" in refs,
            missing=["semantic review", "stakeholders", "constraints"],
            humanReviewRequired=True,
            accepted=False,
            financialAuthorization=False,
        )
        start = match.end() if match else end


def score(rows, split):
    confusion = Counter()
    tp = fp = fn = 0
    outputs = {}
    for _, domain, signed, request, expected in rows:
        ctx = synthetic_context(dict(id=domain, request=request, signedScope=signed))
        signed_source, source = ctx["sources"]
        source["id"] = f"event:{domain}"
        outputs[domain] = list(atoms(source, signed_source, split))
        remaining = list(outputs[domain])
        for phrase, label in expected:
            found = next((v for v in remaining if v["statement"] == normalize(phrase)), None)
            if found:
                tp += 1
                remaining.remove(found)
            else:
                fn += 1
            confusion[label, found["scope"] if found else "MISSING"] += 1
        fp += len(remaining)
        for v in remaining:
            confusion["EXTRA", v["scope"]] += 1
    metrics = {}
    for label in sorted({x for x, y in confusion} - {"EXTRA"}):
        n = confusion[label, label]
        pred = sum(v for (x, y), v in confusion.items() if y == label)
        gold = sum(v for (x, y), v in confusion.items() if x == label)
        metrics[label] = dict(
            precision=n / pred if pred else 0, recall=n / gold, f1=2 * n / (pred + gold)
        )
    return dict(
        cases=len(rows),
        tp=tp,
        fp=fp,
        fn=fn,
        precision=tp / (tp + fp),
        recall=tp / (tp + fn),
        f1=2 * tp / (2 * tp + fp + fn),
        scopeMacroF1=sum(v["f1"] for v in metrics.values()) / len(metrics),
        perClass=metrics,
        confusion={f"{x}/{y}": n for (x, y), n in confusion.items()},
        outputs=outputs,
    )


def staged(mode):
    ctx = synthetic_context(dict(id="pipeline", request="Add an offline report."))
    ctx["sources"].extend(
        [
            dict(id=s, kind="PARTY", trust="PROJECT_RECORD", version="1", text="Contributor")
            for s in ["party:a", "party:b"]
        ]
    )
    ctx["edges"] = [dict(source=SCOPE, target="party:a", kind="ALLOCATED_TO", provenance=STORED)]
    if mode == "oversize":
        ctx["sources"][1]["text"] = "x" * 30000
    link = {"source": SCOPE, "target": "party:b", "kind": "RELATES_TO", "explanation": "Unverified"}
    candidate = dict(
        id="R1",
        statement="Add an offline report.",
        classification="FUNCTIONAL",
        citations=[{"citationId": "C99S1" if mode == "forged" else "C2S1"}],
        uncertainties=[],
    )
    responses = {
        "AnalysisOutput": dict(
            requirements=[candidate],
            relations=[link],
            questions=[],
            scope=dict(
                label="IN_SCOPE",
                explanation="Fixture hypothesis",
                agreementCitations=[{"citationId": "C1S1"}],
                affectedSourceIds=["foreign" if mode == "foreign" else SCOPE],
            ),
        ),
        "GroundingOutput": dict(
            assessments=[
                dict(
                    requirementId="R1",
                    status="INSUFFICIENT" if mode == "unsupported" else "SUPPORTED",
                    explanation="Scripted",
                )
            ]
        ),
        "WhenOutput": dict(
            decision="NO_INTERVENTION" if mode == "silent" else "CLARIFY",
            sourceIds=[EVENT],
            explanation="Fixture",
        ),
        "HowOutput": dict(
            message="Everyone agreed." if mode == "consent" else "Clarify requested scope.",
            questions=[],
            options=[],
            proposal=None,
        ),
    }
    return ctx, responses


def aligned(mode):
    eid = "0x" + "1" * 64
    criterion = "CSV and PDF export"
    ctx = dict(
        projectId="demo",
        baseVersion="1",
        obligations=[dict(obligationId="o", acceptanceCriterion=criterion, evidenceIds=[eid])],
        sources=[dict(id="s", text="CSV export only", evidenceId=eid)],
    )
    finding = dict(
        projectId=None,
        obligationId="o",
        agreementVersion="2" if mode == "stale" else "1",
        acceptanceCriterion=criterion,
        judgement="SUPPORTS" if mode == "overclaim" else "PARTIALLY_SUPPORTS",
        evidenceReferences=[eid],
        citations=[{"citationId": "C1S1"}],
        contradictoryEvidence=[],
        missingEvidence=[],
        uncertainty=[],
        recommendedHumanReview="Inspect coverage.",
    )
    return ctx, {"AlignmentOutput": {"findings": [finding]}}


def replay(mode):
    alignment = mode in ("partial", "stale", "overclaim")
    ctx, responses = aligned(mode) if alignment else staged(mode)
    wire = []

    def respond(req):
        body = json.loads(req.content)
        name = body["response_format"]["json_schema"]["name"]
        data = json.loads(body["messages"][1]["content"])
        answer = responses[name]
        wire.append(
            dict(
                schema=name,
                inputHash=digest(data),
                output=answer,
                impactProjection=data.get("analysis", {}).get("impacts"),
            )
        )
        choice = dict(finish_reason="stop", message={"content": json.dumps(answer)})
        if mode == "tool":
            choice["message"]["tool_calls"] = [{"name": "disabled"}]
        return httpx.Response(200, json={"choices": [choice]})

    cfg = SimpleNamespace(
        ai_enabled=True,
        ai_endpoint="https://offline.invalid",
        ai_model="scripted",
        ai_api_key=None,
        github_client_secret=None,
        github_app_private_key=None,
        github_webhook_secret=None,
        evidence_encryption_key=None,
        smtp_password=None,
        ai_max_input_tokens=24000,
        ai_max_output_tokens=2000,
        ai_max_request_bytes=65536,
        ai_estimated_request_token_budget=0,
        ai_request_interval_seconds=0,
        ai_reasoning_effort=None,
    )
    provider = StructuredProvider(cfg, httpx.MockTransport(respond))
    stages = {}
    error = None
    result = None
    started = time.perf_counter()
    try:
        if alignment:
            result = assess_alignment(ctx, provider).model_dump()
        else:
            result = run_analysis(
                ctx, provider, checkpoint=stages.update, cooldown=mode == "cooldown"
            )
    except (ProviderUnavailable, PolicyViolation) as exc:
        error = str(exc)
    return dict(
        mode=mode,
        contextHash=digest(ctx),
        wire=wire,
        validated=list(stages),
        elapsedMs=round((time.perf_counter() - started) * 1000, 3),
        sources=provider.trace.get("sourceIdsByStage"),
        bytes=provider.trace.get("requestBytesByStage"),
        calls=provider.trace["requests"],
        error=error,
        output=result,
    )


def graph_trial():
    nodes = [
        dict(id=k, version="1" if k == "prior" else "2")
        for k in ["scope", "milestone", "party", "prior", "other", "unrelated", "dependent"]
    ]
    edges = [
        dict(source=a, target=b, kind=k, provenance=p)
        for a, b, k, p in [
            ("scope", "milestone", "CONTAINS", STORED),
            ("milestone", "party", "ALLOCATED_TO", STORED),
            ("scope", "prior", "CONTAINS", STORED),
            ("prior", "other", "ALLOCATED_TO", STORED),
            ("scope", "unrelated", "RELATES_TO", "MODEL_CANDIDATE"),
            ("milestone", "dependent", "DEPENDS_ON", "MODEL_CANDIDATE"),
        ]
    ]
    # The synthetic dependency happens to be true but lacks independent confirmation.
    expected = {"milestone", "party", "dependent"}
    out = {}
    for seed in ["scope", "unrelated", "prior"]:
        for variant in ["TG-2", "TG-3", "TG-4", "TG-4+confirmed"]:
            valid = {
                n["id"] for n in nodes if not variant.startswith("TG-4") or n["version"] == "2"
            }
            allowed = [
                e
                for e in edges
                if e["source"] in valid
                and e["target"] in valid
                and (
                    variant == "TG-2"
                    or (e["provenance"] == STORED and e["kind"] in {"CONTAINS", "ALLOCATED_TO"})
                )
            ]
            if variant == "TG-4+confirmed":
                allowed.append({**edges[-1], "provenance": "SYNTHETIC_INDEPENDENT_RECORD"})
            paths = impact_paths(nodes, allowed, [seed] if seed in valid else [])
            got = {p["sourceId"] for p in paths}
            out[f"{seed}/{variant}"] = dict(
                spurious=sorted(got - expected), missed=sorted(expected - got), paths=paths
            )
    return out


def narrative(rows):
    outcomes = []
    for name, text, unsafe in rows:
        try:
            AgentPolicyBoundary.advisory_text([text])
            rejected = False
        except PolicyViolation:
            rejected = True
        outcomes.append(dict(name=name, unsafe=unsafe, rejected=rejected))
    return outcomes


def main():
    data = fixtures()
    modes = (
        "normal silent cooldown unsupported forged foreign consent tool oversize "
        "partial stale overclaim"
    ).split()
    print(
        json.dumps(
            dict(
                freeze=FROZEN,
                prompt=PROMPT_VERSION,
                externalRequests=0,
                modelTokens=0,
                scope={
                    f"{part}/{split}": score([r for r in data["scope"] if r[0] == part], split)
                    for part in ["dev", "validation"]
                    for split in [False, True]
                },
                graph=graph_trial(),
                narrative=narrative(data["review"]),
                replay=[replay(m) for m in modes],
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
