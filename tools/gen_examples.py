#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 tools/fixtures 重新生成示例 output.md（四模态 + 专项 + Prompt 优化，确定性、离线、无 API）。

示例是技能的对外展示，手写副本必然与模板/编译器漂移；本脚本用金标语义
analysis JSON 直接跑编译器，输出即示例，`verify.py` 断言两者逐字节一致。

用法：
  python tools/gen_examples.py           # 重新生成全部示例 output.md（优化示例另含 input.md）
  python tools/gen_examples.py --check   # 只校验（逐字节），不一致退出 1
退出码：0 成功/一致；1 生成失败或存在差异。
"""
import argparse
import subprocess
import sys
from pathlib import Path

PYTHON = sys.executable
REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "prompt-reverse-engineer-skill"
COMPILER = SKILL / "scripts" / "prompt_compiler.py"
FIXTURES = REPO / "tools" / "fixtures"
EXAMPLES = SKILL / "assets" / "examples"

# 评分任务使用 --auto。预检直接读取随安装包分发的标注样例。
JOBS = [
    {"dir": "lipsync_example", "command": ["preflight"],
     "title": "口型同步离线预检", "fixture": "input.json", "bundled": True},
    {
        "dir": "text_example",
        "fixture": "semantic_text.json",
        "title": "文本模态（GPT-5.5 / Claude 5.5）",
        "command": ["all"],
    },
    {
        "dir": "image_example",
        "fixture": "semantic_image.json",
        "title": "图片模态（默认图片模型）",
        "command": ["all"],
    },
    {
        "dir": "muse_image_example",
        "fixture": "semantic_muse_image.json",
        "title": "Muse Image 专项（多参考图融合 + 空间关系）",
        "command": ["all", "--models", "muse_image"],
    },
    {
        "dir": "video_example",
        "fixture": "semantic_video.json",
        "title": "视频模态（默认视频模型分镜）",
        "command": ["all"],
    },
    {
        "dir": "seedance_example",
        "fixture": "semantic_seedance.json",
        "title": "Seedance 专项（全模态参考 + 素材角色 + 审查清单）",
        "command": ["all", "--models", "seedance"],
    },
    {
        "dir": "story_example",
        "fixture": "semantic_story.json",
        "title": "叙事文本逐场景（剧本 → 图片 + 视频提示词）",
        "command": ["scenes"],
    },
    {
        "dir": "shot_reverse_example",
        "fixture": "semantic_shot_reverse.json",
        "title": "实拍视频逐镜反推（10 秒 3 镜 → 四视频模型独立 Prompt）",
        "command": ["shots"],
    },
    {
        "dir": "shot_reuse_example",
        "fixture": "semantic_shot_reuse.json",
        "title": "镜头复用（局部修改：主体替换 + 保留清单 + 四栏复用计划）",
        "command": ["shots"],
    },
    {
        "dir": "optimize_example",
        "fixture": "semantic_image.json",
        "source": "prompt_optimize_baseline.txt",
        "title": "Prompt 优化（弱结构原稿 → 诊断 → 改写 → 评分对比）",
        "command": ["optimize"],
    },
]

HEADER = (
    "# 示例输出：{title}\n"
    "\n"
    "> 本文件由 `python tools/gen_examples.py` 从 "
    "`tools/fixtures/{fixture}` 生成，请勿手工编辑。\n"
    "\n"
)
HEADER_OPTIMIZE = (
    "# 示例输出：{title}\n"
    "\n"
    "> 本文件由 `python tools/gen_examples.py` 从 "
    "`tools/fixtures/{source}`（原稿）与 `tools/fixtures/{fixture}`（改写稿）生成，"
    "请勿手工编辑。\n"
    "\n"
)


INPUT_HEADER = (
    "# 示例输入：{title}\n"
    "\n"
    "> 本文件是 `tools/fixtures/{source}` 的展示副本，"
    "请勿手工编辑。\n"
    "\n"
    "```text\n"
    "{body}\n"
    "```\n"
)


def render_input(job):
    """渲染优化示例的原稿 input.md（确定性，CRLF 归一化为 LF）。"""
    body = (FIXTURES / job["source"]).read_text(encoding="utf-8")
    body = body.replace("\r\n", "\n").strip("\n")
    return INPUT_HEADER.format(title=job["title"], source=job["source"], body=body)


def render(job):
    """调用编译器生成示例正文（CRLF 归一化为 LF，保证跨平台逐字节一致）。"""
    cmd = [PYTHON, str(COMPILER), *job["command"]]
    if job.get("source"):
        cmd += ["--file", str(FIXTURES / job["source"])]
    folder = EXAMPLES / job["dir"] if job.get("bundled") else FIXTURES
    cmd += ["--analysis", str(folder / job["fixture"]), "--format", "md"]
    if not job.get("bundled"):
        cmd.append("--auto")
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace")[:400]
        raise SystemExit(f"生成 {job['dir']} 失败（退出码 {proc.returncode}）：{detail}")
    body = proc.stdout.decode("utf-8").replace("\r\n", "\n").strip("\n")
    if job.get("bundled"):
        return body + "\n"
    # 编译器正文自带一级标题；降为二级，让示例文件只有一个 H1
    if body.startswith("# "):
        body = "## " + body[2:]
    if job.get("source"):
        header = HEADER_OPTIMIZE.format(
            title=job["title"], source=job["source"], fixture=job["fixture"])
    else:
        header = HEADER.format(title=job["title"], fixture=job["fixture"])
    return header + body + "\n"


def main():
    parser = argparse.ArgumentParser(
        description="重新生成示例 output.md（四模态 + 专项 + Prompt 优化）")
    parser.add_argument("--check", action="store_true",
                        help="只校验仓库示例与生成结果是否逐字节一致")
    args = parser.parse_args()

    failed = 0
    for job in JOBS:
        artifacts = [("output.md", render(job))]
        if job.get("source"):
            artifacts.append(("input.md", render_input(job)))
        for name, expected in artifacts:
            target = EXAMPLES / job["dir"] / name
            if args.check:
                actual = target.read_text(encoding="utf-8") if target.exists() else None
                if actual == expected:
                    print(f"[PASS] {job['dir']}/{name} 与生成结果一致")
                else:
                    failed += 1
                    print(f"[DIFF] {job['dir']}/{name} 已漂移，"
                          "请运行 python tools/gen_examples.py")
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(expected, encoding="utf-8", newline="\n")
                print(f"[OK] 已生成 {target.relative_to(REPO)}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
