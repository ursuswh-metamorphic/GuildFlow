import collections
import json
import re
import time
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import precision_recall_fscore_support
from sklearn.preprocessing import MultiLabelBinarizer

classes = ["ADD", "UPDATE", "REVOKE", "CONFIRM", "REJECT", "CLARIFY", "NOOP"]
cues = {
    "NOOP": r"ignore|no change|unchanged|keep as is|bỏ qua|giữ nguyên",
    "CLARIFY": r"which|what|clarify|nào|làm rõ|\?",
    "REVOKE": r"withdraw|revoke|cancel|drop|rút|hủy|huỷ",
    "REJECT": r"disagree|reject|oppose|object to|không đồng ý|phản đối",
    "CONFIRM": r"(?<!dis)agree|confirm|approve|accept|đồng ý|xác nhận|chấp thuận",
    "UPDATE": r"change|instead|replace|revise|update|switch|sửa|đổi|thay|cập nhật",
    "ADD": r"please|add|need|thêm|cần|hãy",
}


def cue(s):
    return [k for k, v in cues.items() if re.search(v, s.lower())] or ["ADD"]


def read(name):
    return [
        json.loads(s)
        for s in Path("data", name + ".jsonl").read_text(encoding="utf8").splitlines()
    ]


def predict(method, train, text):
    if method == "constant":
        return [["ADD"] for _ in text]
    if method.startswith("cue"):
        return [cue(s)[: 1 if method == "cue1" else None] for s in text]
    if method == "majority":
        return [
            [
                collections.Counter(
                    o for r in train for o in set(r["ops"])
                ).most_common(1)[0][0]
            ]
            for _ in text
        ]
    vec = TfidfVectorizer(analyzer="char", ngram_range=(3, 5))
    db = vec.fit_transform([r["text"] for r in train])
    ids = (vec.transform(text) @ db.T).toarray().argmax(axis=1)
    return [sorted(set(train[i]["ops"])) for i in ids]


def score(g, p):
    conv = MultiLabelBinarizer(classes=classes).fit([])
    a, b = conv.transform(g), conv.transform(p)
    prec, rec, f, s = precision_recall_fscore_support(a, b, zero_division=0)
    return {
        "n": len(g),
        "exact": int((a == b).all(axis=1).sum()),
        "p": prec.mean(),
        "r": rec.mean(),
        "f": f.mean(),
        "by_class": {
            k: [x, y, z, int(w)] for k, x, y, z, w in zip(classes, prec, rec, f, s)
        },
    }


def run():
    dev = read("dev")
    result = {}
    timing = {}
    for split in ["dev", "validation"]:
        rows = read(split)
        for method in ["constant", "majority", "nearest", "cue1", "cueAll"]:
            name = split + "-" + method
            raw = []
            start = time.perf_counter()
            for project in sorted({r["project"] for r in rows}):
                train = [r for r in dev if r["project"] != project]
                test = [r for r in rows if r["project"] == project]
                out = predict(method, train, [r["text"] for r in test])
                raw.extend(
                    [r["project"], r["turn"], sorted(set(r["ops"])), p]
                    for r, p in zip(test, out, strict=True)
                )
            timing[name] = round((time.perf_counter() - start) * 1000, 3)
            report = {}
            for n in [8, 16, 32, 64, 128]:
                g, p = zip(*[(g, p) for _, t, g, p in raw if t <= n])
                report[n] = score(g, p)
            result[name] = {"prefix": report, "raw": raw}
            print(name, round(report[128]["f"], 4), report[128]["exact"])
    for f, x in [("ops", result), ("runtime", timing)]:
        Path(f + ".json").write_text(
            json.dumps(x, ensure_ascii=False) + "\n", encoding="utf8", newline="\n"
        )


if __name__ == "__main__":
    run()
