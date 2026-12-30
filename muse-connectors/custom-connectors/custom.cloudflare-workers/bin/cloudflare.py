#!/usr/bin/env python3
"""Cloudflare helper using the stored custom.cloudflare-workers credential.

Commands:
  surrogate            Print only the hsurr: surrogate for use as
                       CLOUDFLARE_API_TOKEN by wrangler.
  verify               GET /accounts/{id}/tokens/verify, proves the account token works (needs CLOUDFLARE_ACCOUNT_ID).
  accounts             GET /accounts, lists accounts the token can see.
  kv_create <title>    POST create a KV namespace in the account.
  kv_list              GET list KV namespaces in the account.
  zones [name]         GET list zones, optionally filtered by exact name.
  dns_list <zone_id>   GET list DNS records in a zone.
  dns_create <zone_id> <type> <name> <content> [proxied]
                       POST create a DNS record. proxied defaults to false.
  dns_delete <zone_id> <record_id>
                       DELETE a DNS record.
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import (
    add_surrogate_to_request,
    dynamic_credential_entry,
    read_json_response,
)

BASE = "https://api.cloudflare.com/client/v4"
ALLOWED = ["api.cloudflare.com"]
CRED = "custom.cloudflare-workers"
ACCOUNT_ID = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method, path, payload=None):
    url = BASE + path
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    add_surrogate_to_request(request, CRED, allowed_hosts=ALLOWED)
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
        return read_json_response(response)


def require_account():
    if not ACCOUNT_ID:
        print("CLOUDFLARE_ACCOUNT_ID is not set", file=sys.stderr)
        return None
    return ACCOUNT_ID


def main():
    if len(sys.argv) < 2:
        print(
            "usage: cloudflare.py <surrogate|verify|accounts|kv_create <title>|kv_list>",
            file=sys.stderr,
        )
        return 2
    cmd = sys.argv[1]
    if cmd == "surrogate":
        entry = dynamic_credential_entry(CRED, "access_token")
        print(entry["surrogate"])
        return 0
    if cmd == "verify":
        account = require_account()
        if account is None:
            return 2
        print(json.dumps(call("GET", f"/accounts/{account}/tokens/verify"), indent=2))
        return 0
    if cmd == "accounts":
        print(json.dumps(call("GET", "/accounts"), indent=2))
        return 0
    if cmd == "kv_create":
        if len(sys.argv) < 3:
            print("usage: cloudflare.py kv_create <title>", file=sys.stderr)
            return 2
        account = require_account()
        if account is None:
            return 2
        print(
            json.dumps(
                call(
                    "POST",
                    f"/accounts/{account}/storage/kv/namespaces",
                    {"title": sys.argv[2]},
                ),
                indent=2,
            )
        )
        return 0
    if cmd == "kv_list":
        account = require_account()
        if account is None:
            return 2
        print(
            json.dumps(
                call("GET", f"/accounts/{account}/storage/kv/namespaces"),
                indent=2,
            )
        )
        return 0
    if cmd == "zones":
        path = "/zones"
        if len(sys.argv) > 2:
            path += "?name=" + sys.argv[2]
        print(json.dumps(call("GET", path), indent=2))
        return 0
    if cmd == "dns_list":
        if len(sys.argv) < 3:
            print("usage: cloudflare.py dns_list <zone_id>", file=sys.stderr)
            return 2
        print(json.dumps(call("GET", f"/zones/{sys.argv[2]}/dns_records"), indent=2))
        return 0
    if cmd == "dns_create":
        if len(sys.argv) < 6:
            print(
                "usage: cloudflare.py dns_create <zone_id> <type> <name> <content> [proxied]",
                file=sys.stderr,
            )
            return 2
        proxied = len(sys.argv) > 6 and sys.argv[6].lower() == "true"
        payload = {
            "type": sys.argv[3],
            "name": sys.argv[4],
            "content": sys.argv[5],
            "proxied": proxied,
            "ttl": 1,
        }
        print(
            json.dumps(
                call("POST", f"/zones/{sys.argv[2]}/dns_records", payload),
                indent=2,
            )
        )
        return 0
    if cmd == "dns_delete":
        if len(sys.argv) < 4:
            print("usage: cloudflare.py dns_delete <zone_id> <record_id>", file=sys.stderr)
            return 2
        print(
            json.dumps(
                call("DELETE", f"/zones/{sys.argv[2]}/dns_records/{sys.argv[3]}"),
                indent=2,
            )
        )
        return 0
    print(f"unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
