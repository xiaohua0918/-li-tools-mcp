#!/usr/bin/env python3
"""ModelScope API helper.
Usage:
  modelscope.py models
  modelscope.py chat <model-id> <prompt>
"""
import json, sys, urllib.request
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

HOSTS = ["api-inference.modelscope.cn", "studio-amd-dev-llm-gateway.api-inference.modelscope.net"]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")

def call(req):
    add_surrogate_to_request(req, "custom.modelscope", allowed_hosts=HOSTS)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as r:
            return r.status, read_json_response(r)
    except Exception as e:
        body = ""
        if hasattr(e, "read"):
            try: body = e.read().decode("utf-8", "replace")[:500]
            except Exception: pass
        print(json.dumps({"error": type(e).__name__, "detail": str(e)[:300], "body": body}, ensure_ascii=False))
        sys.exit(1)

def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "models":
        status, data = call(urllib.request.Request("https://api-inference.modelscope.cn/v1/models"))
        ids = [m.get("id") for m in data.get("data", [])][:30]
        print(json.dumps({"status": status, "count_shown": len(ids), "models": ids}, ensure_ascii=False))
    elif len(sys.argv) == 4 and sys.argv[1] == "chat":
        body = json.dumps({"model": sys.argv[2], "messages": [{"role": "user", "content": sys.argv[3]}], "max_tokens": 2000}).encode()
        req = urllib.request.Request("https://studio-amd-dev-llm-gateway.api-inference.modelscope.net/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"})
        status, data = call(req)
        text = ""
        try: text = data["choices"][0]["message"]["content"]
        except Exception: pass
        print(json.dumps({"status": status, "reply": text[:2000]}, ensure_ascii=False))
    else:
        print(json.dumps({"error": "usage: modelscope.py models | chat <model-id> <prompt>"})); return 2

if __name__ == "__main__":
    sys.exit(main())
