"""从明确的 Git 提交导出可复现的全量 ZIP 与 SHA-256 清单。"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/niobium617/prompt-reverse-engineer-skill"


def git(*args):
    return subprocess.check_output(["git", "-c", "core.autocrlf=false", "-c", "core.eol=lf", *args], cwd=ROOT)


def build(commit, directory):
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise SystemExit("请指定完整的小写提交 SHA")
    archive = git("archive", "--format=tar", commit)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
        files = {}
        for member in tar:
            if member.isdir():
                continue
            if (not member.isfile() or member.name.startswith("/") or
                    ".." in member.name.split("/") or "\\" in member.name):
                raise SystemExit(f"不支持的归档项 {member.name}")
            files[member.name] = tar.extractfile(member).read()
    version = files["VERSION"].decode().strip()
    plugin = "platform-adapters/codex/prompt-reverse-engineer/.codex-plugin/plugin.json"
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or json.loads(files[plugin])["version"] != version:
        raise SystemExit("版本不一致")
    name = f"prompt-reverse-engineer-v{version}"
    directory.mkdir(parents=True, exist_ok=True)
    package = directory / (name + ".zip")
    checksum = directory / (package.name + ".sha256")
    if checksum.exists() or package.exists() or "SOURCE.json" in files:
        raise SystemExit("输出已存在或 SOURCE.json 冲突")
    meta = {"version": version, "commit": commit, "source": f"{REPO}/tree/{commit}",
            "tree": git("rev-parse", commit + "^{tree}").decode().strip()}
    files["SOURCE.json"] = (json.dumps(meta, indent=2) + "\n").encode()
    with zipfile.ZipFile(package, "x") as out:
        for path in sorted(files):
            entry = zipfile.ZipInfo(f"{name}/{path}")  # 固定时间，存储模式避免 zlib 版本差异
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            out.writestr(entry, files[path])
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    with checksum.open("x", encoding="ascii", newline="\n") as fh:
        fh.write(f"{digest}  {package.name}\n")
    print(commit, digest, package.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    build(args.commit, args.out)
