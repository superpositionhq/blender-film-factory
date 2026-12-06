"""A stdio tool for running Blender in the solver room. The controller never executes supplied code."""
import base64
import json
from pathlib import Path
import sys

# Python -I prevents loading modules from the solver's current directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from isolation import open_regular, run_blender


def reply(request, work, exe):
    method = request["method"]
    if method == "initialize":
        return {"protocolVersion": request["params"]["protocolVersion"], "capabilities": {"tools": {}},
                "serverInfo": {"name": "factory-blender", "version": "1"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": "blender", "description":
                "Run Blender in the private solver folder. Pass Blender command-line arguments as a list. "
                "Use --python-expr for inspection, editing or writing a script. Optionally return a PNG preview. "
                "On macOS use Cycles CPU for previews. The supplied scene keeps its authored engine on submission.",
                "inputSchema": {"type": "object", "required": ["args"], "additionalProperties": False,
                "properties": {"args": {"type": "array", "items": {"type": "string"}},
                               "image": {"type": "string", "description": "Optional preview PNG filename in the room."}}}}]}
    if method != "tools/call" or request["params"]["name"] != "blender":
        raise ValueError("Unsupported request")
    payload = request["params"]["arguments"]
    args = payload["args"]
    if not isinstance(args, list) or not all(isinstance(arg, str) for arg in args):
        raise ValueError("Expected an array of Blender arguments")
    result = run_blender(exe, ["--python-exit-code", "3", *args], work, timeout=300)
    content = [{"type": "text", "text": f"Blender exit {result.returncode}\n{result.stdout}"}]
    if result.returncode == 0 and payload.get("image"):
        name = payload["image"]
        if Path(name).name != name or not name.lower().endswith(".png"):
            raise ValueError("Expected one PNG filename")
        with open_regular(work / name) as f:
            data = f.read(8 * 1024 * 1024 + 1)
        if len(data) > 8 * 1024 * 1024 or not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Expected a PNG no larger than 8 MiB")
        content.append({"type":"image", "mimeType":"image/png","data":base64.b64encode(data).decode("ascii")})
    return {"content": content, "isError": result.returncode != 0}


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve(strict=True)
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        try:
            answer = {"result": reply(request, work, sys.argv[2])}
        except Exception as err:
            answer = {"error": {"code": -32603, "message": str(err)}}
        print(json.dumps({"jsonrpc":"2.0","id":request["id"],**answer}),flush=True)
