"""Run from ri5. One owner-authorized recovery dispatch, separate journal."""

import json
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ri5"))
from harness import execute, key
from score_followup import export
from score_verification import evaluate, read, summarize
from verify_live import DB, request

OUT = Path(__file__).resolve().parent
REC = "private/ri6-resume.sqlite"


def ledger(db):
    with closing(sqlite3.connect("file:" + db + "?mode=ro", uri=True)) as con:
        return con.execute("select k,status,start from calls order by rowid").fetchall()


def original():
    rows = read("verification")
    if [r["status"] for r in rows] != ["ok"] * 3 + ["http429"] or len(
        evaluate(rows)
    ) != 64:
        raise ValueError("bad archive")
    return rows


def replay():
    rows = original()
    last = json.loads((OUT / "completion.json").read_bytes())
    if len(last) != 1 or last[0]["start_delta_s"] - rows[-1]["start_delta_s"] < 65:
        raise ValueError("recovery")
    if last[0]["status"] == "http429":
        assert evaluate(rows[:3] + last) == evaluate(rows)
        print("HTTP 429 preserved, 30/40")
        return
    values = evaluate(rows[:3] + last)
    if len(values) != 86:
        raise ValueError("not complete")
    result = {"counts": summarize(values), "rows": values}
    print(result["counts"])
    (OUT / "completed_scores.json").write_bytes(
        (json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode()
    )


def live():
    from gemini import Gemini, check_policy, client, discover, genai

    rows = original()
    log = ledger(DB)
    if [(a, b) for a, b, _ in log] != [
        (r["digest"], r["status"]) for r in rows
    ] or time.time() - log[-1][2] < 65:
        raise ValueError("journal mismatch")
    journal = REC
    destination = Path("private/ri6-resume.json")
    for stage, name in [("resume", "extraction-v2"), ("recheck", "intent-v3")]:
        if sys.argv[1] == stage:
            break
        previous = ledger(journal)
        if (
            len(previous) != 1
            or previous[0][:2] != (rows[-1]["digest"], "http429")
            or time.time() - previous[0][2] < 65
        ):
            raise ValueError("prior stop mismatch")
        journal = f"private/ri6-{name}.sqlite"
        destination = Path(f"private/ri6-{name}.json")
    if Path(journal).exists():
        raise ValueError("spent journal")
    policy = read("private/free")
    spec = request(3)
    if key(spec) != rows[-1]["digest"] or genai.__version__ != spec["sdk"]:
        raise ValueError("drift")
    with client() as c:
        if check_policy(policy, discover(c)) != spec["model"]:
            raise ValueError("policy")
        try:
            execute(Gemini(c), journal, spec, 1)
        finally:
            row = export(journal, destination, 1)[0]
            row["start_delta_s"] = round(ledger(journal)[0][2] - log[0][2], 3)
            destination.write_bytes(
                (json.dumps([row], ensure_ascii=False, indent=1) + "\n").encode()
            )
            print(row["status"], row["ms"], row["usage"])


if __name__ == "__main__":
    if sys.argv[1:] == ["replay"]:
        replay()
    elif sys.argv[1:] in (["resume"], ["recheck"], ["intent"]):
        try:
            live()
        except Exception as error:  # noqa: BLE001 - redact provider errors
            print(type(error).__name__)
            sys.exit(1)
