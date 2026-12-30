#!/usr/bin/env python3
"""OpenRouter helper using the stored custom.openrouter credential.

Commands:
  list_free   List models with $0 prompt and completion pricing.
  key_info    Show the authenticated key usage/limits from /api/v1/key.
  surrogate   Print only the hsurr: surrogate for use by Pi auth.json command.
"""
import json
import sys
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import (
    add_surrogate_to_request,
    dynamic_credential_entry,
    read_json_response,
)

BASE = "https://openrouter.ai/api/v1"
ALLOWED = ["openrouter.ai"]
CRED = "custom.openrouter"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def get(path):
    request = urllib.request.Request(BASE + path)
    add_surrogate_to_request(request, CRED, allowed_hosts=ALLOWED)
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
        return read_json_response(response)


def main():
    if len(sys.argv) < 2:
        print("usage: openrouter.py <list_free|key_info|surrogate>", file=sys.stderr)
        return 2
    cmd = sys.argv[1]
    if cmd == "surrogate":
        entry = dynamic_credential_entry(CRED, "access_token")
        print(entry["surrogate"])
        return 0
    if cmd == "key_info":
        print(json.dumps(get("/key"), indent=2))
        return 0
    if cmd == "list_free":
        data = get("/models")
        free = []
        for m in data.get("data", []):
            pricing = m.get("pricing", {})
            try:
                prompt = float(pricing.get("prompt", "1"))
                completion = float(pricing.get("completion", "1"))
            except (TypeError, ValueError):
                continue
            if prompt == 0 and completion == 0:
                free.append(
                    {
                        "id": m.get("id"),
                        "name": m.get("name"),
                        "context_length": m.get("context_length"),
                        "pricing": pricing,
                    }
                )
        print(json.dumps({"count": len(free), "free_models": free}, indent=2))
        return 0
    print(f"unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
