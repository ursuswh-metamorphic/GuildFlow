from uuid import uuid4

from conftest import ORIGIN, bind, setup_team, sign_in


def test_guild_membership_does_not_grant_private_project_access(api):
    people, guild, project = setup_team(api)
    lead, _, _, client, _ = people
    outsider = sign_in(api, "guild-member@example.com")
    bind(outsider)
    invited = lead.post(
        f"/guilds/{guild['id']}/invites", {"email": outsider.user["email"], "role": "member"}
    )
    assert invited.status_code == 201
    assert (
        outsider.post(
            "/invites/accept", {"token": api.state.mailer.token(outsider.user["email"])}
        ).status_code
        == 200
    )
    assert outsider.get("/guilds").json()["items"][0]["id"] == guild["id"]
    assert outsider.get(f"/projects/{project['id']}").status_code == 404
    assert outsider.get(f"/projects/{project['id']}/agreements").status_code == 404
    assert outsider.get("/projects").json()["items"] == []
    assert client.get("/guilds").json()["items"] == []
    assert client.get(f"/projects/{project['id']}").status_code == 200
    assert client.get(f"/guilds/{guild['id']}/members").status_code == 404
    assert outsider.get(f"/projects/{uuid4()}").status_code == 404


def test_invitation_email_expiry_replay_and_scope(api):
    from datetime import UTC, datetime, timedelta
    from uuid import UUID

    from sqlalchemy.orm import Session

    from app.workspace.models import Invite

    lead = sign_in(api, "admin@example.com")
    receiver = sign_in(api, "receiver@example.com")
    attacker = sign_in(api, "attacker@example.com")
    guild = lead.post("/guilds", {"name": "A"}).json()
    invite = lead.post(
        f"/guilds/{guild['id']}/invites", {"email": receiver.user["email"], "role": "member"}
    )
    key = "invite/" + invite.json()["id"]
    assert receiver.get("/inbox").json()["items"][0]["event_key"] == key
    assert attacker.get("/inbox").json()["items"] == []
    assert attacker.post("/inbox/read", {"keys": [key]}).status_code == 404
    token = api.state.mailer.token(receiver.user["email"])
    assert attacker.post("/invites/accept", {"token": token}).status_code == 401
    with Session(api.state.engine) as db, db.begin():
        db.get(Invite, UUID(invite.json()["id"])).expires_at = datetime.now(UTC) - timedelta(
            seconds=1
        )
    assert receiver.post("/invites/accept", {"token": token}).status_code == 401
    lead.post(f"/guilds/{guild['id']}/invites", {"email": receiver.user["email"], "role": "member"})
    token = api.state.mailer.token(receiver.user["email"])
    assert receiver.post("/invites/accept", {"token": token}).status_code == 200
    assert receiver.post("/invites/accept", {"token": token}).status_code == 401
    assert (
        receiver.post(
            f"/guilds/{guild['id']}/invites", {"email": attacker.user["email"], "role": "admin"}
        ).status_code
        == 403
    )
    assert (
        lead.post(
            f"/guilds/{guild['id']}/invites", {"email": attacker.user["email"], "role": "CLIENT"}
        ).status_code
        == 422
    )


def test_administrators_do_not_gain_project_privileges_and_last_admin_is_retained(api):
    people, guild, project = setup_team(api)
    lead = people[0]
    other = sign_in(api, "second-admin@example.com")
    assert (
        lead.client.patch(
            f"/api/v1/guilds/{guild['id']}/members/{lead.user['id']}",
            json={"role": "member"},
            headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf},
        ).status_code
        == 409
    )
    lead.post(f"/guilds/{guild['id']}/invites", {"email": other.user["email"], "role": "admin"})
    assert (
        other.post(
            "/invites/accept", {"token": api.state.mailer.token(other.user["email"])}
        ).status_code
        == 200
    )
    assert other.get(f"/projects/{project['id']}").status_code == 404
    assert len(other.get(f"/guilds/{guild['id']}/members").json()["items"]) == 2
    changed = other.client.patch(
        f"/api/v1/guilds/{guild['id']}/members/{lead.user['id']}",
        json={"role": "member"},
        headers={"Origin": ORIGIN, "X-CSRF-Token": other.csrf},
    )
    assert changed.status_code == 200
    # Off-chain guild demotion changes no project coordinator or financial party.
    assert lead.get(f"/projects/{project['id']}").json()["leadUserId"] == lead.user["id"]


def test_only_lead_can_set_eligible_bound_distinct_parties(api):
    people, _, project = setup_team(api)
    lead, second, _, _, _ = people
    current = {"parties": project["parties"]}
    assert second.put(f"/projects/{project['id']}/parties", current).status_code == 403
    bad = {"parties": [dict(p) for p in current["parties"]]}
    bad["parties"][1]["walletAddress"] = bad["parties"][0]["walletAddress"]
    assert lead.put(f"/projects/{project['id']}/parties", bad).status_code == 422
    outsider = sign_in(api, "uninvited@example.com")
    bind(outsider)
    bad = {"parties": [dict(p) for p in current["parties"]]}
    replaced = next(p for p in bad["parties"] if p["userId"] == second.user["id"])
    replaced["userId"] = outsider.user["id"]
    replaced["walletAddress"] = outsider.wallet
    assert lead.put(f"/projects/{project['id']}/parties", bad).status_code == 404
    assert lead.get(f"/projects/{project['id']}").json()["parties"] == current["parties"]
    assert lead.put(f"/projects/{project['id']}/parties", current).status_code == 200


def test_project_creation_requires_membership_bound_wallet_and_correct_chain(api):
    lead = sign_in(api, "lead@example.com")
    outsider = sign_in(api, "outside@example.com")
    guild = lead.post("/guilds", {"name": "One"}).json()
    body = {"name": "Private", "chainId": 31337, "leadWalletAddress": lead.wallet}
    assert outsider.post(f"/guilds/{guild['id']}/projects", body).status_code == 404
    assert lead.post(f"/guilds/{guild['id']}/projects", body).status_code == 422
    bind(lead)
    assert lead.post(f"/guilds/{guild['id']}/projects", dict(body, chainId=1)).status_code == 422
    created = lead.post(f"/guilds/{guild['id']}/projects", body)
    assert created.status_code == 201
    assert created.json()["financialSummary"] is None
    assert created.json()["chainProjectId"] is None


def test_one_user_multiple_guilds_and_cursor_pagination(api):
    person = sign_in(api, "multiple@example.com")
    for name in ["One", "Two", "Three"]:
        assert person.post("/guilds", {"name": name}).status_code == 201
    first = person.get("/guilds?limit=2").json()
    assert len(first["items"]) == 2 and first["nextCursor"]
    last = person.get("/guilds?limit=2&cursor=" + first["nextCursor"]).json()
    assert len(last["items"]) == 1 and last["nextCursor"] is None
    assert len({g["id"] for g in first["items"] + last["items"]}) == 3
