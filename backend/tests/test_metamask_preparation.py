import copy

from scripts.prepare_metamask_p0 import BROWSER, signing_manifest


def test_browser_scenario_never_mutates_original_and_replaces_only_lead():
    old = "0x0f12709ae4bb04d12ff4a40d8832ccefac5a3ff9"
    other = "0x" + "ab" * 20
    original = {
        "projectId": "old",
        "version": "4",
        "prevHash": "old-hash",
        "contributors": [old, other],
        "client": "client",
        "resolver": "resolver",
        "registry": "registry",
        "escrow": "escrow",
        "chainId": "44005",
        "milestones": [
            {
                "budget": "2000000",
                "allocations": [
                    {"payee": other, "amount": "1000000"},
                    {"payee": old, "amount": "1000000"},
                ],
            }
        ],
    }
    before = copy.deepcopy(original)
    result = signing_manifest(
        original, {"chainProjectId": "new-project", "name": "MetaMask P0 signing-only"}, 1000
    )
    assert original == before
    assert result["projectId"] == "new-project"
    assert result["title"] == "MetaMask P0 signing-only"
    assert result["version"] == "1" and int(result["prevHash"], 16) == 0
    assert result["contributors"] == sorted([BROWSER, other])
    assert result["milestones"][0]["budget"] == "2000000"
    assert result["milestones"][0]["allocations"][0]["payee"] == BROWSER
    for key in ["client", "resolver", "registry", "escrow", "chainId"]:
        assert result[key] == original[key]
    assert int(result["signDeadline"]) < int(result["milestones"][0]["submissionDeadline"])
