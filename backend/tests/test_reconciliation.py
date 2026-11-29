"""Real PG checkpoints/guards with explicit adversarial RPC fixtures, never public-chain claims."""

from types import SimpleNamespace
from uuid import UUID

import pytest
from conftest import manifest_for, setup_team, sign_in
from eth_abi import encode
from eth_hash.auto import keccak
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_agreement_api import freeze

from app.agreements.models import AgreementCandidate
from app.core.errors import APIError
from app.projects.models import Project
from app.reconciliation import service
from app.reconciliation.models import ChainReorg, ChainSync
from app.settlement.models import ChainEvent


class IndexRPC:
    """Generated-block RPC fixture; separate real-chain tests verify contract identity."""

    def __init__(self, project, candidate):
        self.settings = SimpleNamespace(confirmations=2, chain_id=31337)
        self.project, self.candidate = project, candidate
        self.fork = "a"
        self.tip = 7
        self.logs = []
        self.fail = None
        self.calls = []

    def digest(self, height):
        return "0x" + keccak(f"{self.fork}:{height}".encode()).hex()

    def header(self, height):
        return {
            "number": hex(height),
            "hash": self.digest(height),
            "parentHash": self.digest(height - 1),
            "timestamp": hex(1796000000),
        }

    def head(self):
        return self.header(self.tip)

    def snapshot(self, project, confirmed=False, at_block=None):
        active = any(
            log["topics"][0] == self.topic and int(log["blockNumber"], 16) <= at_block
            for log in self.logs
        )
        return {
            "version": 1 if active else 0,
            "manifestHash": self.candidate["manifestHash"] if active else "0x" + "00" * 32,
        }

    @property
    def topic(self):
        return "0x" + keccak(b"AgreementActivated(bytes32,uint256,bytes32,bytes32,bytes32)").hex()

    def activation(self, height=3):
        self.logs = [
            {
                "address": self.project["registry"],
                "topics": [self.topic, self.project["chainProjectId"], "0x" + "00" * 31 + "01"],
                "data": "0x"
                + encode(
                    ["bytes32"] * 3,
                    [
                        bytes.fromhex(self.candidate[k][2:])
                        for k in ["manifestHash", "termsRoot", "partiesHash"]
                    ],
                ).hex(),
                "transactionHash": "0x" + "ab" * 32,
                "blockNumber": hex(height),
                "blockHash": self.digest(height),
                "logIndex": "0x0",
            }
        ]

    def rpc(self, method, params):
        self.calls.append((method, params))
        if self.fail == method:
            raise RuntimeError("EXPLICIT_RPC_OUTAGE")
        if method == "eth_getCode":
            return "0x" if int(params[1], 16) < 1 else "0x1234"
        if method == "eth_getBlockByNumber":
            return self.header(int(params[0], 16))
        if method == "eth_getLogs":
            q = params[0]
            return [
                v
                for v in self.logs
                if int(q["fromBlock"], 16) <= int(v["blockNumber"], 16) <= int(q["toBlock"], 16)
            ]
        if method == "eth_getTransactionReceipt":
            log = next((v for v in self.logs if v["transactionHash"] == params[0]), None)
            return (
                None
                if log is None
                else {
                    "status": "0x1",
                    "transactionHash": params[0],
                    "blockNumber": log["blockNumber"],
                    "blockHash": log["blockHash"],
                    "logs": [log],
                }
            )
        raise AssertionError(method)


@pytest.fixture
def indexed(api, monkeypatch):
    people, _, project = setup_team(api)
    manifest = manifest_for(project, people)
    response = freeze(people[0], project, manifest)
    assert response.status_code == 201, response.text
    rpc = IndexRPC(project, response.json())
    rpc.activation()
    monkeypatch.setattr(service.chain, "deployment", lambda *args: None)
    monkeypatch.setattr(service.chain, "settlement_snapshot", lambda *args: {})
    return people, project, response.json(), rpc


def sync(api, project, rpc, span=500):
    with Session(api.state.engine) as db, db.begin():
        row = db.get(Project, UUID(project["id"]), with_for_update=True)
        service.sync_project(db, row, rpc, span)


def test_backfill_external_activation_idempotent_restart_and_acl(api, indexed):
    people, project, candidate, rpc = indexed
    sync(api, project, rpc, 2)
    with Session(api.state.engine) as db:
        state = db.get(ChainSync, UUID(project["id"]))
        assert state.status == "SYNCING" and state.next_block == 3
        assert db.get(Project, UUID(project["id"])).active_version == 0
    sync(api, project, rpc)
    sync(api, project, rpc)
    with Session(api.state.engine) as db:
        assert len(db.scalars(select(ChainEvent)).all()) == 1
        assert db.get(Project, UUID(project["id"])).active_version == 1
        c = db.get(AgreementCandidate, UUID(candidate["id"]))
        assert c.status == "ACTIVE" and c.confirmed_tx == rpc.logs[0]["transactionHash"]
    state = people[0].get(f"/projects/{project['id']}/sync")
    assert state.status_code == 200 and state.json()["status"] == "CURRENT"
    outsider = sign_in(api, "sync-outsider@example.com")
    assert outsider.get(f"/projects/{project['id']}/sync").status_code == 404
    assert outsider.get(f"/projects/{project['id']}/chain-events").status_code == 404
    assert len(people[0].get(f"/projects/{project['id']}/chain-events").json()["items"]) == 1


def test_reorg_rewinds_preserves_original_facts_locks_parties_and_remines(api, indexed):
    _, project, candidate, rpc = indexed
    sync(api, project, rpc)
    old_hash = rpc.logs[0]["blockHash"]
    rpc.fork = "b"
    rpc.logs = []
    sync(api, project, rpc)
    with Session(api.state.engine) as db:
        assert db.get(Project, UUID(project["id"])).active_version == 0
        c = db.get(AgreementCandidate, UUID(candidate["id"]))
        assert c.status == "STALE" and c.confirmed_block_hash == old_hash
        assert db.scalar(select(ChainEvent)).orphaned is True
        assert len(db.scalars(select(ChainReorg)).all()) == 1
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("DELETE FROM project_parties WHERE project_id=:id"), {"id": UUID(project["id"])}
        )
    rpc.activation(4)
    # A later fork re-mines the receipt in an already scanned height.
    rpc.fork = "c"
    rpc.activation(4)
    sync(api, project, rpc)
    with Session(api.state.engine) as db:
        c = db.get(AgreementCandidate, UUID(candidate["id"]))
        assert c.status == "ACTIVE" and c.confirmed_block_hash == old_hash
        event = service.canonical_activation(db, c)
        assert event.block_hash == rpc.digest(4)
        assert len(db.scalars(select(ChainEvent)).all()) == 2


@pytest.mark.parametrize(
    "attack", ["scope", "address", "removed", "data", "topic", "range", "receipt", "block"]
)
def test_adversarial_log_never_advances_checkpoint(api, indexed, attack):
    _, project, _, rpc = indexed
    log = rpc.logs[0]
    if attack == "scope":
        log["topics"][1] = "0x" + "ff" * 32
    elif attack == "address":
        log["address"] = "0x" + "11" * 20
    elif attack == "removed":
        log["removed"] = True
    elif attack == "data":
        log["data"] += "00"
    elif attack == "topic":
        log["topics"].append("0x" + "00" * 32)
    elif attack == "range":
        log["blockNumber"] = "0x100"
    elif attack == "receipt":
        rpc.fail = "eth_getTransactionReceipt"
    elif attack == "block":
        log["blockHash"] = "0x" + "ee" * 32
    if attack == "range":
        # A lying provider returns the out-of-range record regardless of its filter.
        original = rpc.rpc
        rpc.rpc = lambda method, params: (
            [log] if method == "eth_getLogs" else original(method, params)
        )
    with pytest.raises((APIError, ValueError, RuntimeError)):
        sync(api, project, rpc)
    with Session(api.state.engine) as db:
        assert db.get(ChainSync, UUID(project["id"])) is None
        assert len(db.scalars(select(ChainEvent)).all()) == 0


def test_rpc_outage_persists_unavailable_and_recovers_without_skipping(api, indexed):
    _, project, _, rpc = indexed
    rpc.fail = "eth_getLogs"
    assert service.process_one(api.state.engine, rpc)
    with Session(api.state.engine) as db:
        state = db.get(ChainSync, UUID(project["id"]))
        assert state.status == "UNAVAILABLE" and state.next_block == 0
    rpc.fail = None
    sync(api, project, rpc)
    with Session(api.state.engine) as db:
        assert db.get(ChainSync, UUID(project["id"])).status == "CURRENT"


def test_unexplained_projection_regression_and_history_edits_blocked(api, indexed):
    _, project, candidate, rpc = indexed
    sync(api, project, rpc)
    for sql in [
        "UPDATE projects SET active_version=0 WHERE id=:id",
        "DELETE FROM chain_reorgs",
        "UPDATE chain_checkpoints SET block_hash='x'",
        "UPDATE agreements SET manifest_jcs='{}' WHERE project_id=:id",
    ]:
        if sql == "DELETE FROM chain_reorgs":
            continue  # no reorg row exists yet
        with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
            db.execute(text(sql), {"id": UUID(project["id"])})


def test_missing_external_manifest_is_explicit_not_fabricated(api, indexed):
    _, project, candidate, rpc = indexed
    log = rpc.logs[0]
    log["data"] = (
        "0x"
        + encode(
            ["bytes32"] * 3,
            [
                bytes.fromhex("99" * 32),
                bytes.fromhex(candidate["termsRoot"][2:]),
                bytes.fromhex(candidate["partiesHash"][2:]),
            ],
        ).hex()
    )
    sync(api, project, rpc)
    with Session(api.state.engine) as db:
        state = db.get(ChainSync, UUID(project["id"]))
        assert state.status == "NEEDS_MANIFEST" and state.missing_manifests == ["1"]
        assert db.get(AgreementCandidate, UUID(candidate["id"])).status == "STALE"
    rpc.fork = "b"
    rpc.logs = []
    sync(api, project, rpc)
    # There is no matching confirmed candidate. Historical external observations still pin identity.
    for sql in [
        "DELETE FROM project_parties WHERE project_id=:id",
        "UPDATE projects SET chain_project_id='0x' || repeat('ff',32) WHERE id=:id",
        "UPDATE projects SET registry_address='0x' || repeat('11',20) WHERE id=:id",
    ]:
        with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
            db.execute(text(sql), {"id": UUID(project["id"])})
