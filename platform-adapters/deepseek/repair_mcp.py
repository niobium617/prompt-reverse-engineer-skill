"""APS 的工作区级 stdio MCP 服务。仅接受镜号和动作，不接受路径或命令。"""
import contextlib
import io
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "prompt-reverse-engineer-skill" / "scripts"))
from prompt_compiler import repair_action

TOOL = {
    "name": "repair_action",
    "description": ("只改当前工作区 draft.json 中一个镜头的画面动作。先读原稿，"
                    "保留未要求修改的细节。自动核对切点，生成 Seedance 和 Kling 整片文字稿与报告。"),
    "inputSchema": {
        "type": "object", "additionalProperties": False,
        "properties": {
            "shot": {"type": "integer", "minimum": 1, "description": "镜号，从 1 开始"},
            "action": {"type": "string", "minLength": 1, "maxLength": 1000,
                       "description": "替换后的完整画面动作，包含要保留的细节"},
        },
        "required": ["shot", "action"],
    },
}


def call_tool(params):
    args = params.get("arguments")
    diagnostic = io.StringIO()
    failed = True
    try:
        if (params.get("name") != TOOL["name"] or not isinstance(args, dict)
                or set(args) != {"shot", "action"}):
            raise ValueError("只接受 repair_action 的 shot 和 action。")
        draft = Path("draft.json")
        if not draft.is_file() or draft.is_symlink() or draft.resolve().parent != Path.cwd().resolve():
            raise ValueError("请在当前工作区提供普通文件 draft.json。")
        with contextlib.redirect_stderr(diagnostic):
            text = repair_action(draft, args["shot"], args["action"])
        failed = False
    except SystemExit:
        text = diagnostic.getvalue().strip() or "返修未通过。"
    except (OSError, ValueError) as exc:
        text = f"无法完成返修。{exc}"
    return {"content": [{"type": "text", "text": text}], "isError": failed}


def respond(request):
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request"}}
    if "id" not in request:
        return None
    response = {"jsonrpc": "2.0", "id": request["id"]}
    method = request.get("method")
    params = request.get("params", {})
    if not isinstance(params, dict):
        response["error"] = {"code": -32602, "message": "Invalid params"}
    elif method == "initialize":
        response["result"] = {"protocolVersion": "2025-11-25", "capabilities": {"tools": {}},
                              "serverInfo": {"name": "aps-repair", "version": "1.0.0"}}
    elif method == "ping":
        response["result"] = {}
    elif method == "tools/list":
        response["result"] = {"tools": [TOOL]}
    elif method == "tools/call":
        response["result"] = call_tool(params)
    else:
        response["error"] = {"code": -32601, "message": "Method not found"}
    return response


if __name__ == "__main__":
    for line in sys.stdin.buffer:
        try:
            message = respond(json.loads(line))
        except (UnicodeError, json.JSONDecodeError):
            message = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if message is not None:
            print(json.dumps(message, ensure_ascii=True), flush=True)
