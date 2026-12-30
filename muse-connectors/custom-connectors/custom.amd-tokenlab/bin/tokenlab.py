#!/usr/bin/env python3
"""AMD Token Lab helper using the stored custom.amd-tokenlab credential.

OpenAI-compatible API at https://api.tokenlab.amd.com/v1 (AMD Instinct/Radeon
hosted open models, beta). New accounts start with 5 points valid 30 days,
rate limit 30 requests/minute per key (official page, checked 2026-12-27).

Commands:
  models                          GET /v1/models, list model ids.
  chat --model ID --prompt TEXT   POST /v1/chat/completions, one user turn.
                                  Optional --max-tokens N (default 64).
"""
import argparse
import json
import sys
import urllib.error
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

BASE = "https://api.tokenlab.amd.com/v1"
ALLOWED = ["api.tokenlab.amd.com"]
CRED = "custom.amd-tokenlab"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method)
    if data is not None:
        request.add_header("Content-Type", "application/json")
    add_surrogate_to_request(request, CRED, allowed_hosts=ALLOWED)
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=120) as response:
            return read_json_response(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:2000]
        print(json.dumps({"error": exc.code, "body": body}, indent=2))
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("models")
    chat = sub.add_parser("chat")
    chat.add_argument("--model", required=True)
    chat.add_argument("--prompt", required=True)
    chat.add_argument("--max-tokens", type=int, default=64)
    args = parser.parse_args()

    if args.cmd == "models":
        data = call("GET", "/models")
        models = [
            {"id": m.get("id"), "owned_by": m.get("owned_by")}
            for m in data.get("data", [])
        ]
        print(json.dumps({"count": len(models), "models": models}, indent=2))
        return 0
    if args.cmd == "chat":
        data = call(
            "POST",
            "/chat/completions",
            {
                "model": args.model,
                "messages": [{"role": "user", "content": args.prompt}],
                "max_tokens": args.max_tokens,
            },
        )
        choices = data.get("choices", [])
        print(
            json.dumps(
                {
                    "model": data.get("model"),
                    "reply": choices[0].get("message", {}).get("content") if choices else None,
                    "finish_reason": choices[0].get("finish_reason") if choices else None,
                    "usage": data.get("usage"),
                    "cost": data.get("cost"),
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
