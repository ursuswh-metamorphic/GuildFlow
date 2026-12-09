"""Offline inspection and isolated pure-function smoke; never import upstream entrypoints."""

import __future__
import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

root = Path(sys.argv[1]).resolve()
report = {"networkCalls": 0, "installedUpstreamDependencies": False, "repositories": {}, "smokes": {}}
for name in ["ReqLens", "ProMediate-Eval"]:
    repo = root / name
    sha = subprocess.check_output(["git", "-c", f"safe.directory={repo.as_posix()}",
                                   "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    parsed, failures, inventory = 0, [], []
    for path in sorted(repo.rglob("*.py")):
        try:
            source = path.read_text(encoding="utf-8-sig")
            tree = ast.parse(source)
            parsed += 1
            symbols = [n.name for n in ast.walk(tree)
                       if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
            prompts = [n.targets[0].id for n in tree.body if isinstance(n, ast.Assign)
                       and isinstance(n.targets[0], ast.Name) and "SYSTEM" in n.targets[0].id]
            inventory.append({"path": path.relative_to(repo).as_posix(), "symbols": symbols,
                              "prompts": prompts, "sha256": hashlib.sha256(source.encode()).hexdigest()})
        except SyntaxError as error:
            failures.append({"path": path.relative_to(repo).as_posix(), "line": error.lineno,
                             "error": error.msg})
        except UnicodeDecodeError:
            failures.append({"path": path.relative_to(repo).as_posix(),
                             "error": "Not valid UTF-8 source; not executed"})
    report["repositories"][name] = {"commit": sha, "parsedFiles": parsed,
                                    "syntaxFailures": failures, "inventory": inventory}


def pure_function(path, name, namespace=None):
    """Only selected, manually inspected metric bodies; skip all top-level imports/clients."""
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(node))
    module = ast.Module(body=[node], type_ignores=[])
    namespace = namespace or {}
    exec(compile(module, str(path), "exec", flags=__future__.annotations.compiler_flag), namespace)
    return namespace[name]


req = root / "ReqLens/ReqLens_evaluation/src/reqlens_eval/metrics"
track1 = pure_function(req / "track1.py", "compute_track1_unit_result",
                       {"Track1UnitResult": SimpleNamespace})
artifact = SimpleNamespace(seeded_fake_requirement_ids=["fake"], gold_requirement_ids=["gold"],
                           candidate_pool=["fake", "gold"], unit_id="smoke", artifact_id="smoke")
result = track1(artifact, [SimpleNamespace(candidate_id="gold", status="accepted")], [], "offline")
assert result.uar == 1.0 and result.hrr == 0.0 and result.grr == 0.0
report["smokes"]["ReqLens_missing_fake_decision"] = {"uar": result.uar, "hrr": result.hrr,
                                                        "grr": result.grr, "passed": True}
track2 = pure_function(req / "track2.py", "compute_track2_unit_result",
                       {"Track2UnitResult": SimpleNamespace})
result = track2(SimpleNamespace(seed_registry=[1, 2], unit_id="smoke", artifact_id="smoke"),
                [SimpleNamespace(verdict="detected")], "offline")
assert result.defect_leakage_rate == 0.5
report["smokes"]["ReqLens_missing_defect_verdict"] = {"dlr": result.defect_leakage_rate,
                                                       "passed": True}
evaluation = root / "ProMediate-Eval/scripts/evaluation.py"
success = pure_function(evaluation, "evaluate_success_rate")
assert success({"issue": [1.0] * 10, "overall": [1.0] * 10}) == 1.0
assert success({"issue": [0.2] * 10}) == 0.0
frequency = pure_function(evaluation, "evaluate_frequency")
negative = frequency(["0: Alice: hello", "1: Bob: hello"])
assert negative == -0.5
report["smokes"]["ProMediate_metrics"] = {"success_checks_passed": True,
    "no_mediator_frequency_observed": negative,
    "limitation": "Upstream subtracts one mediator turn; not reused as a GuildFlow metric"}
output = Path(__file__).parents[1] / "ai/upstream-inspection.json"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"repositories": {k: {n: v[n] for n in ["commit", "parsedFiles", "syntaxFailures"]}
                                   for k, v in report["repositories"].items()},
                  "smokes": report["smokes"], "networkCalls": 0}, indent=2))
