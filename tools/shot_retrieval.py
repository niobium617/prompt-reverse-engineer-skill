"""Replay the frozen round-ten shot retrieval benchmark with Python 3.10+."""
import argparse
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "benchmarks" / "shot_retrieval"
STAGES = ("nine", "surface", "mirror", "weak", "joint")
MODES = ("raw", "5", "7", "8", "8s", "nine", "same", *STAGES[1:])
CORRECTIONS = {"能看见自行车", "汽车和自行车同框", "自行车在汽车右边"}


def load(name):
    with (ROOT / f"{name}.jsonl").open(encoding="utf-8") as src:
        return [json.loads(line) for line in src]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(rows, times, n):
    queries = {r["query"] for r in rows}
    require(len(rows) == len(queries) == n, "query count or duplicate")
    for row in rows:
        q = row["query"]
        require(len(q) <= 12 and len(set(row["gold"])) == len(row["gold"]), q)
        require(set(row["gold"]) <= times.keys(), q)
        lists = [row["old"][m] for m in MODES[:5]]
        for m in STAGES:
            require(len(row[m]) == 3, (q, m))
            lists.append([k for k, _, _ in row[m]])
        for ids in lists:
            require(len(ids) <= 3 and set(ids) <= times.keys(), q)
            for a, b in combinations(ids, 2):
                require(a.split("-")[0] != b.split("-")[0] or abs(times[a] - times[b]) >= 4000, q)
    return queries


def returned(row, mode, cut):
    if mode in row["old"]:
        return row["old"][mode]
    if mode == "nine":
        cut = 0.39
    stage = "nine" if mode == "same" else mode
    return [k for k, score, fail in row[stage] if not fail and score >= cut]


def grade(rows, mode, cut, corrected=False):
    hits, false = [], []
    positives = right = total = 0
    for row in rows:
        q = row["query"]
        gold = set(row["gold"])
        if corrected and q in CORRECTIONS:
            gold.update(f"B09-{i}" for i in range(4))
        ids = returned(row, mode, cut)
        positives += bool(gold)
        total += len(ids)
        right += len(gold.intersection(ids))
        if gold.intersection(ids):
            hits.append(q)
        elif not gold and ids:
            false.append(q)
    return dict(hit=len(hits), pos=positives, fp=len(false), neg=len(rows) - positives,
                correct=right, total=total, hits=hits, fps=false)


def calibrate(rows):
    budget = grade(rows, "nine", 0.39)["fp"]

    def objective(cut):
        s = grade(rows, "joint", cut)
        return -max(0, s["fp"] - budget), s["hit"], -s["fp"], cut

    return max((i / 1000 for i in range(340, 451, 5)), key=objective)


def directions(left, right, axis):
    """Return (left, right) or (above, below) for all pairs. None means missing boxes."""
    if not left or not right:
        return None

    def area(b):
        return (b[2] - b[0]) * (b[3] - b[1])

    def center(b):
        return (b[axis] + b[axis + 2]) / 2

    offsets = []
    for a, b in product(left, right):
        w, h = (max(0, min(a[i+2], b[i+2]) - max(a[i], b[i])) for i in (0, 1))
        if w * h / (area(a) + area(b) - w * h) < 0.7:
            offsets.append(center(a) - center(b))
    return any(d <= -0.08 for d in offsets), any(d >= 0.08 for d in offsets)


def spatial(rows, frames):
    gold = {r["query"]: set(r["gold"]) for r in rows}
    counts = Counter()
    pairs = [
        ("狗", "人", "狗和人同框", "狗在人的", "左右"),
        ("人", "自行车", "人和自行车同框", "人在自行车", "左右"),
        ("人", "汽车", "人和汽车同框", "人在汽车", "左右"),
        ("人", "船", "人和小船同框", "人在船的", "左右"),
        ("自行车", "汽车", "汽车和自行车同框", "自行车在汽车", "左右"),
        ("狗", "球", "狗和球同框", "狗在球的", "左右"),
        ("人", "船", "人和小船同框", "人在船的", "上下"),
        ("人", "自行车", "人和自行车同框", "人在自行车", "上下"),
        ("篮球架", "人", "画面里有篮球架", "篮球架在人的", "上下"),
        ("狗", "人", "狗和人同框", "狗在人的", "上下"),
    ]
    for a, b, both, stem, signs in pairs:
        axis = int(signs == "上下")
        yes = [gold[stem + s + ("方" if axis else "边")] for s in signs]
        require(yes[0] | yes[1] <= gold[both], stem)
        for k in gold[both]:
            boxes = frames[k]["boxes"]
            pred = directions(boxes.get(a), boxes.get(b), axis)
            expected = tuple(k in ids for ids in yes)
            counts["missing" if pred is None else "correct" if pred == expected else "wrong"] += 1
    return dict(counts)


def diagnostics(frames, mode):
    known = [f for f in frames if f["count"] is not None]
    result = {"count": [sum(min(f[mode]["count"], 4) == f["count"] for f in known), len(known)]}
    for key in ("water", "grass", "mirror", "dog", "phone", "bike", "car"):
        yes = [f for f in frames if key in f["gold"]]
        tp = sum(f[mode][key] for f in yes)
        result[key] = [tp, len(yes), sum(f[mode][key] for f in frames) - tp, len(frames) - len(yes)]
    return result


def replay():
    sources = load("sources")
    require(len({s["page"] for s in sources}) == len({s["id"] for s in sources}) == 79, "sources")
    times = {f"{s['id']}-{i}": ms for s in sources for i, ms in enumerate(s["ms"])}
    frames = {r["id"]: r for r in load("frames")}
    out = {}
    for name, prefixes, size, n in (("calibration", "CP", 210, 90), ("blind", "BQ", 295, 96),
                                    ("video", "B", 276, 96)):
        db = {k: v for k, v in times.items() if k[0] in prefixes}
        require(len(db) == size, name)
        rows = load(name)
        queries = validate(rows, db, n)
        if name == "calibration":
            calibration_queries = queries
            cut = calibrate(rows)
            out["cut"] = cut
        else:
            require(queries.isdisjoint(calibration_queries), "shared calibration query")
            if name == "blind":
                require(frames.keys() == db.keys(), "blind frame set")
                video_gold = {r["query"]: [k for k in r["gold"] if k.startswith("B")] for r in rows}
            else:
                require(video_gold == {r["query"]: r["gold"] for r in rows}, "video gold")
        scores = {m: grade(rows, m, cut) for m in MODES}
        out[name] = scores
        if name != "calibration":
            scores["review"] = {m: grade(rows, m, cut, True) for m in ("nine", "joint")}
            scores["spatial"] = spatial(rows, frames)
            scores["groups"] = {g: {m: grade([r for r in rows if r["group"] == g], m, cut)
                                     for m in ("nine", "joint")} for g in dict.fromkeys(r["group"] for r in rows)}
    out["frames"] = {m: diagnostics(list(frames.values()), m) for m in ("nine", "joint")}
    return out


def check(result):
    require(result["cut"] == 0.35, "calibration changed")
    for name, before, after in [
        ("calibration", (39, 54, 17, 36), (47, 54, 8, 36)),
        ("blind", (32, 50, 18, 46), (35, 50, 13, 46)),
        ("video", (24, 36, 25, 60), (28, 36, 20, 60)),
    ]:
        for m, expected in (("nine", before), ("joint", after)):
            require(tuple(result[name][m][k] for k in ("hit", "pos", "fp", "neg")) == expected, (name, m))
    require(result["blind"]["spatial"] == {"correct": 13, "wrong": 1, "missing": 37}, "directions")
    require(result["frames"]["joint"]["count"] == [223, 267], "count")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="include per-query hits and false alarms")
    args = parser.parse_args()
    result = replay()
    check(result)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print("short-query threshold", result["cut"])
    for name in ("calibration", "blind", "video"):
        for mode in ("nine", "joint"):
            s = result[name][mode]
            print(f"{name:12} {mode:5} hit {s['hit']}/{s['pos']}  false {s['fp']}/{s['neg']}")
    print("blind directions", result["blind"]["spatial"])


if __name__ == "__main__":
    main()
