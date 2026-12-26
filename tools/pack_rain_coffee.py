"""将排练卡、刻意带偏移的候选稿与实际编译器打成离线试做包。"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "docs/rain-coffee"
SKILL = ROOT / "prompt-reverse-engineer-skill"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / ".tmp/rain-coffee-trial.zip")
    output = parser.parse_args().output
    if output.exists():
        parser.error("试做包已存在，请用 --output 指定新文件名")
    draft = (CASE / "draft.json").read_bytes()
    candidate = json.loads(draft)
    shots = candidate["semantic_analysis"]["shots"]
    if [(s["shot_no"], s["duration_s"]) for s in shots] != [(1, 5), (2, 5), (3, 5)]:
        raise ValueError("排练卡已变化，请同步调整试做条件")
    shots[1]["duration_s"] = 4.8
    output.parent.mkdir(parents=True, exist_ok=True)
    # 已有试用包可能仍在交接，避免默默覆盖。
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as z:
        z.write(CASE / "新人试做.txt", "先读我.txt")
        z.write(CASE / "trial.py", "check.py")
        launcher = (CASE / "核对返修.cmd").read_text(encoding="utf-8")
        z.writestr("核对返修.cmd", launcher.replace("\n", "\r\n").encode("utf-8"))
        z.writestr("repair.json", json.dumps(candidate, ensure_ascii=False, indent=2) + "\n")
        z.writestr("source/draft.json", draft)
        z.writestr("source/feedback.json", '{"failed_shots":[2]}\n')
        z.write(ROOT / "LICENSE", "source/LICENSE")
        z.write(SKILL / "scripts/prompt_compiler.py", "source/scripts/prompt_compiler.py")
        for model in ("seedance", "kling"):
            path = f"assets/templates/{model}.json"
            z.write(SKILL / path, "source/" + path)
    print(output)


if __name__ == "__main__":
    main()
