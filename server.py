"""Li 的 MCP 小工具（魔搭 MCP 广场部署）：标准库实现 JSON-RPC over stdio。
工具：image_info（图片尺寸/格式）、text_count（中英文字数统计）。
"""
import base64, io, json, sys
from PIL import Image

TOOLS = [
    {"name": "image_info", "description": "返回 base64 图片的宽高和格式",
     "inputSchema": {"type": "object", "properties": {"image_base64": {"type": "string"}},
                     "required": ["image_base64"]}},
    {"name": "text_count", "description": "统计文本总字数、中文数、英文词数",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}},
                     "required": ["text"]}},
]

def call_tool(name, args):
    if name == "image_info":
        img = Image.open(io.BytesIO(base64.b64decode(args["image_base64"])))
        return {"width": img.width, "height": img.height, "format": img.format}
    if name == "text_count":
        t = args["text"]
        return {"total": len(t),
                "chinese": sum(1 for c in t if "\u4e00" <= c <= "\u9fff"),
                "english_words": len([w for w in t.split() if w.isascii()])}
    raise ValueError(f"unknown tool {name}")

def handle(req):
    method, rid = req.get("method"), req.get("id")
    if method == "initialize":
        result = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                  "serverInfo": {"name": "li-tools", "version": "1.0.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        p = req.get("params", {})
        out = call_tool(p.get("name"), p.get("arguments", {}))
        result = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]}
    elif method == "ping":
        result = {}
    else:
        return {"jsonrpc": "2.0", "id": rid,
                "error": {"code": -32601, "message": f"method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": rid, "result": result}

if __name__ == "__main__":
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            resp = handle(json.loads(line))
        except Exception as e:
            resp = {"jsonrpc": "2.0", "id": None,
                    "error": {"code": -32603, "message": type(e).__name__}}
        if resp.get("id") is not None or "error" in resp:
            print(json.dumps(resp, ensure_ascii=False), flush=True)
