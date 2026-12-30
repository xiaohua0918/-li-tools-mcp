#!/usr/bin/env python3
"""Kaggle API helper. Usage: kaggle.py get <path>  (path like /api/v1/kernels/list?pageSize=1)"""
import json, sys, urllib.request
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")

def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("get","post"):
        print(json.dumps({"error": "usage: kaggle.py get|post <path> (post reads JSON body from stdin)"})); return 2
    path = sys.argv[2]
    if not path.startswith("/api/v1/"):
        print(json.dumps({"error": "path must start with /api/v1/"})); return 2
    body = sys.stdin.buffer.read() if sys.argv[1]=="post" else None
    req = urllib.request.Request("https://www.kaggle.com" + path, data=body, method="POST" if body is not None else "GET", headers={"Content-Type":"application/json"} if body is not None else {})
    add_surrogate_to_request(req, "custom.kaggle", allowed_hosts=["www.kaggle.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=30) as r:
            data = read_json_response(r)
            print(json.dumps({"status": r.status, "data": data}, ensure_ascii=False)[:4000])
    except Exception as e:
        print(json.dumps({"error": type(e).__name__, "detail": str(e)[:500]})); return 1

if __name__ == "__main__":
    sys.exit(main())
