"""《雨夜咖啡》试用包入口。只调用随包编译器，保留每次检查的报告。"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"


def run(*args):
    return subprocess.run(
        [sys.executable, "-I", "-X", "utf8", SOURCE / "scripts/prompt_compiler.py", *args],
        cwd=ROOT, capture_output=True, encoding="utf-8",
    )


def main():
    attempt = Path(mkdtemp(prefix="result-", dir=ROOT))
    print(f"本轮文件在 {attempt.name} 文件夹。")
    diff = run("diff", "--before", "source/draft.json", "--after", "repair.json",
               "--feedback", "source/feedback.json")
    if diff.stdout:
        (attempt / "diff.json").write_text(diff.stdout, encoding="utf-8")
    if diff.returncode:
        print(diff.stderr.strip())
        if diff.stdout:
            report = json.loads(diff.stdout)
            for change in report["timing_changes"]:
                if change["shot_no"] in report["outside_scope"]:
                    a, b = change["before"], change["after"]
                    print(f"镜头 {change['shot_no']} 从 {a['start_s']:g}–{a['end_s']:g} 秒"
                          f"变成 {b['start_s']:g}–{b['end_s']:g} 秒。")
        print("本轮未生成提示词。请检查 repair.json 后重试。")
        return diff.returncode
    report = json.loads(diff.stdout)
    if report["changed_shots"] != [{"shot_no": 2, "fields": ["subject_action"]}]:
        print("练习要求只改变镜头 2 的 subject_action，请对照原稿。")
        return 4
    result = run("shots", "--analysis", "repair.json", "--timeline")
    if result.returncode:
        print(result.stderr.strip())
        return result.returncode
    timeline = json.loads(result.stdout)["timeline"]
    if any(p["filter"]["injection_flags"] for p in timeline["prompts"]):
        print("检测到需人工检查的指令，请检查动作描述。")
        return 5
    (attempt / "timeline.json").write_text(result.stdout, encoding="utf-8")
    for p in timeline["prompts"]:
        (attempt / (p["model"] + ".txt")).write_text(p["text"] + "\n", encoding="utf-8")
    print("返修范围通过。", " / ".join(s["range"] for s in timeline["segments"]))
    print("请打开 seedance.txt 和 kling.txt 核对动作与时间。")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
