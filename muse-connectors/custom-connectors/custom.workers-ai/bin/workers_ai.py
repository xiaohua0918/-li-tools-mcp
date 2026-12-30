#!/usr/bin/env python3
"""Cloudflare Workers AI helper. Reuses custom.cloudflare-workers credential.

Commands:
  verify                 GET account token verify
  models                 GET list/search models (needs Workers AI Read)
  chat <prompt> [model]  POST OpenAI-compatible chat completions
Default model: @cf/qwen/qwen3-30b-a3b-fp8
Free allocation: 10,000 Neurons/day, resets 00:00 UTC (08:00 Beijing).
Requires token permission: Account > Workers AI > Edit (Read alone cannot run inference).
"""
import json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
ACCT = "1587442f013844789b1742859aa0fdc2"
BASE = f"https://api.cloudflare.com/client/v4/accounts/{ACCT}"
CRED = "custom.cloudflare-workers"
DEFAULT_MODEL = "@cf/qwen/qwen3-30b-a3b-fp8"
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): raise RuntimeError("redirect refused")
def call(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    add_surrogate_to_request(req, CRED, allowed_hosts=["api.cloudflare.com"])
    try:
        with urllib.request.build_opener(NR()).open(req, timeout=120) as r:
            return r.status, read_json_response(r)
    except urllib.error.HTTPError as e:
        try: body = json.loads(e.read().decode())
        except Exception: body = {"error": "non-json"}
        return e.code, body
def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    cmd = sys.argv[1]
    if cmd == "verify":
        s, b = call("GET", "/tokens/verify")
    elif cmd == "models":
        s, b = call("GET", "/ai/models/search?per_page=20")
    elif cmd == "chat":
        if len(sys.argv) < 3:
            print("usage: workers_ai.py chat <prompt> [model]"); return 2
        model = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_MODEL
        s, b = call("POST", "/ai/v1/chat/completions",
                    {"model": model, "messages": [{"role": "user", "content": sys.argv[2]}], "max_tokens": 512})
    else:
        print(__doc__); return 2
    print("HTTP", s)
    print(json.dumps(b, indent=2, ensure_ascii=False)[:4000])
    return 0 if s == 200 else 1
if __name__ == "__main__":
    sys.exit(main())
