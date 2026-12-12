from copy import deepcopy
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_intelligence import FixtureProvider, enqueue, issue_and_event
from test_work_items_api import activated

from app.intelligence.provider import ProviderUnavailable
from app.intelligence.service import process_one, run_analysis
from scripts.evaluate_intelligence import synthetic_context


class StopComposition(FixtureProvider):
    def complete(self, task, data, schema):
        if task == "how":
            raise ProviderUnavailable("CONTEXT_LIMIT")
        return super().complete(task, data, schema)


def test_validated_stage_callback_retains_observations_without_complete_result():
    context = synthetic_context({"id": "partial", "request": "Add a separate calendar."})
    observations = {}

    def checkpoint(values):
        observations.update(deepcopy(values))

    with pytest.raises(ProviderUnavailable, match="CONTEXT_LIMIT"):
        run_analysis(context, StopComposition(), checkpoint=checkpoint)
    assert set(observations) == {"analysis", "grounding", "impacts", "when"}
    assert observations["grounding"]["assessments"][0]["status"] == "SUPPORTED"
    assert observations["when"]["decision"] == "OFFER_OPTIONS"


def test_failed_job_retains_stages_but_cannot_submit_preferences_or_proposals(api):
    people, project, _, _ = activated(api)
    project = people[0].get(f"/projects/{project['id']}").json()
    base, issue, _ = issue_and_event(people[0], project)
    pending = enqueue(api, people[0], project, issue).json()
    assert process_one(api.state.engine, api.state.settings, api.state.registry, StopComposition)
    job = people[0].get(base).json()["analyses"][0]
    assert job["status"] == "FAILED" and job["result"] is None
    assert job["stageResults"]["analysis"]["scope"]["label"] == "OUT_OF_SCOPE"
    assert job["stageResults"]["grounding"] and job["stageResults"]["when"]
    assert job["stageResults"]["mediation"] is None
    prefix = f"/intelligence/analyses/{pending['id']}"
    assert (
        people[0]
        .post(
            prefix + "/preferences",
            {
                "analysisId": pending["id"],
                "optionId": "O1",
                "decision": "APPROVE",
                "note": "",
            },
        )
        .status_code
        == 409
    )
    assert (
        people[0]
        .post(
            prefix + "/reviews",
            {
                "expectedContextHash": job["contextHash"],
                "decision": "REJECT",
                "reviewed": True,
            },
        )
        .status_code
        == 409
    )
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE ai_analysis_jobs SET stage_results='{}' WHERE id=:id"),
            {"id": UUID(job["id"])},
        )


def test_running_stage_observations_cannot_be_rewritten_in_postgres(api):
    people, project, _, _ = activated(api)
    project = people[0].get(f"/projects/{project['id']}").json()
    base, issue, _ = issue_and_event(people[0], project)
    job = enqueue(api, people[0], project, issue).json()
    checked = []

    class AttackStage(StopComposition):
        def complete(self, task, data, schema):
            if task == "ground":
                with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
                    db.execute(
                        text("UPDATE ai_analysis_jobs SET stage_results='{}' WHERE id=:id"),
                        {"id": UUID(job["id"])},
                    )
                checked.append(True)
            return super().complete(task, data, schema)

    process_one(api.state.engine, api.state.settings, api.state.registry, AttackStage)
    assert checked == [True]
    assert people[0].get(base).json()["analyses"][0]["stageResults"]["analysis"]
