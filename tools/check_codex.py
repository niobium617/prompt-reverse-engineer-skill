"""用本地 Codex skills/list 和实际安装副本复核，不发起模型请求。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
NAME = "prompt-reverse-engineer"
PLUGIN = NAME + "@aps-local"


def discover(cwd):
    def rpc(method, params, request_id=None):
        msg = {"method": method, "params": params}
        if request_id is not None:
            msg["id"] = request_id
        print(json.dumps(msg), file=server.stdin, flush=True)
        if request_id is None:
            return
        for line in server.stdout:
            reply = json.loads(line)
            if reply.get("id") == request_id:
                if "error" in reply:
                    raise RuntimeError(f"{method} 请求失败")
                return reply["result"]
        raise RuntimeError(f"{method} 未收到响应，请检查 Codex CLI 版本")

    with subprocess.Popen(["codex", "app-server"], cwd=cwd, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, encoding="utf-8") as server:
        timer = threading.Timer(30, server.kill)
        timer.start()
        try:
            init = rpc("initialize", {"clientInfo": {"name": "aps_check", "version": "1"}}, 1)
            rpc("initialized", {})
            data = rpc("skills/list", {"cwds": [str(cwd)], "forceReload": True}, 2)
            server.stdin.close()
            code = server.wait(timeout=8)
            print(f"codex app-server exit={code}")
            if code:
                raise RuntimeError("Codex 服务退出异常")
        finally:
            timer.cancel()
            if server.poll() is None:
                server.kill()

    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    cache = Path(init["codexHome"]) / "plugins/cache/aps-local" / NAME / version / "skills"
    paths = [Path(s["path"]) for row in data["data"] for s in row["skills"]
             if s.get("pluginId") == PLUGIN and s.get("enabled")
             and s["name"].split(":")[-1] == NAME]
    if len(paths) != 1 or paths[0].resolve() != (cache / "SKILL.md").absolute():
        raise RuntimeError(f"未唯一识别已启用的 {PLUGIN} {version} 缓存，请检查安装位置和版本")
    print(f"skills/list OK {PLUGIN} {version}")
    return paths[0].parent / "scripts"


def check(cwd):
    scripts = discover(cwd)

    def run(script, *args):
        path = scripts / script
        source = ROOT / "prompt-reverse-engineer-skill/scripts" / script
        if path.read_bytes() != source.read_bytes():
            raise RuntimeError(f"{script} 缓存与安装包不一致")
        proc = subprocess.run([sys.executable, "-B", "-S", str(path), *args],
                              cwd=cwd, stdout=subprocess.PIPE, timeout=30)
        print(f"{script} {args[0] if script == 'prompt_compiler.py' else ''} exit={proc.returncode}")
        proc.check_returncode()
        return json.loads(proc.stdout)

    fixtures = ROOT / "tools/fixtures"
    wf = cwd / "workflow.json"
    run("analyze_workflow.py", str(fixtures / "workflow_api.json"), "-o", str(wf))
    report = run("prompt_compiler.py", "workflow", "--report", str(wf),
                 "--target", "libtv", "--format", "json")
    platform = report["platform"]
    if (platform["id"] != "libtv" or platform["loaded"] is not True
            or platform["mapping_loaded"] is not True
            or report["counts"] != {"compatible": 1, "degraded": 7, "incompatible": 3}):
        raise RuntimeError("LibTV 自动映射或节点计数异常")
    print("LibTV loaded=true mapping_loaded=true nodes=1/7/3")
    result = run("prompt_compiler.py", "compile", "--analysis",
                 str(fixtures / "semantic_text.json"), "--models", "gpt4_claude")
    if not any(p["model"] == "gpt4_claude" and p["kind"] == "replicate"
               and "电动牙刷" in p["text"] for p in result["prompts"]):
        raise RuntimeError("文案编译结果不符合预期")
    print("compile OK gpt4_claude replicate")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        local = ROOT / ".tmp"
        local.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=local) as folder:
            check(Path(folder))
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        sys.exit(f"安装验收失败：{exc}")
