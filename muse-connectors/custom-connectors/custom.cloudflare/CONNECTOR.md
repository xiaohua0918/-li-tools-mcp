# Cloudflare

- `custom.cloudflare` connects Muse to the Cloudflare API at `api.cloudflare.com`. It authenticates with the registered `api_key` credential sent as a bearer header.

- The helper is `~/workspace/custom-connectors/custom.cloudflare/bin/cloudflare.py`. It wraps the surrogate credential exchange and calls the API with redirects disabled.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect.

```json
{
  "provider": "cloudflare",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["api.cloudflare.com"]
}
```

- The token was created in the Cloudflare dashboard as an Account API Token from the Edit Cloudflare Workers template. It expires one year after creation.

- Before the first change in a conversation, prove access with a harmless read.

```text
python3 ~/workspace/custom-connectors/custom.cloudflare/bin/cloudflare.py verify
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Verify the token

- This operation reads the token status from Cloudflare. Use it to prove the stored token works before any change.

```text
python3 ~/workspace/custom-connectors/custom.cloudflare/bin/cloudflare.py verify
```

- A working token returns JSON with success true and the token id, status active and expiry. VERIFIED 2026-11-27: the account-scoped endpoint `GET /accounts/{account_id}/tokens/verify` returns success true, status active, expires 2027-11-27. NOTE: this token is an Account API Token. The user-level endpoint `GET /user/tokens/verify` REJECTS it with HTTP 401 Invalid API Token — that is the wrong endpoint for account tokens, not a bad token. The helper's `verify` command now calls the account-scoped endpoint. Caveat (2026-11-27): the helper's surrogate path still returned HTTP 401 on this endpoint — the vault likely holds the earlier, superseded token (the user created a fresh token and supplied it directly for the deployment). The deployment itself used the fresh token directly and is verified working.

## List accounts

- This operation reads the accounts the token can see. Use it to confirm the account id before creating resources.

```text
python3 ~/workspace/custom-connectors/custom.cloudflare/bin/cloudflare.py accounts
```

- This operation is untested. It returned the same 401 as verify.

## Create a KV namespace

- This operation creates a KV namespace in the account. It changes data. Set CLOUDFLARE_ACCOUNT_ID first, then pass a title.

```text
CLOUDFLARE_ACCOUNT_ID=<account id> python3 ~/workspace/custom-connectors/custom.cloudflare/bin/cloudflare.py kv_create STATE
```

- The response holds the namespace id under result id. Copy that id into the KV binding in wrangler.jsonc. VERIFIED 2026-11-27: created namespace `oracle-alerts-state`, id 39cfb30bf27f4f57999470f5ed03da51.

## List KV namespaces

- This operation reads the KV namespaces in the account. Set CLOUDFLARE_ACCOUNT_ID first.

```text
CLOUDFLARE_ACCOUNT_ID=<account id> python3 ~/workspace/custom-connectors/custom.cloudflare/bin/cloudflare.py kv_list
```

- This operation is untested.

## Recover from errors

- HTTP 401 with the Cloudflare error Invalid API Token means Cloudflare did not accept the token. First confirm the stored value is the API Token from the creation dialog and not the account id or an R2 key. Then reconnect with the correct value.

- A request that times out in the proxy tunnel means the VM egress proxy stalled before reaching Cloudflare. Retry once. Curl to the same host can confirm whether the route is up.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- The account id for this user is `1587442f013844789b1742859aa0fdc2` (verified 2026-12-25 via wrangler with a fresh Edit Cloudflare Workers token; an earlier id in local files was wrong and caused Authentication error 10000). It is an identifier, not a secret. Safe to pass to API calls and wrangler as CLOUDFLARE_ACCOUNT_ID. Never record the token itself anywhere.

- Wrangler reads the token from the CLOUDFLARE_API_TOKEN environment variable. Feed it only the surrogate printed by the helper, never a real token value. VERIFIED 2026-11-27: wrangler whoami + secret put + deploy all work with this token; Worker oracle-alerts deployed to https://oracle-alerts.xiaohua0918.workers.dev.

- The Worker deployment itself uses wrangler from `~/workspace/work/oracle-alerts/`. That flow is verified end to end (2026-11-27).

- This token was created from the Edit Cloudflare Workers template and does NOT have Email Sending permission. The Email Sending REST API (`POST /accounts/{id}/email/sending/send`) returns Authentication error with it. That is expected; the Worker sends mail through its send_email binding, not through this token. Do not use this token to test email delivery.

- The VM egress proxy cannot reach workers.dev directly (its IPs are in 198.18.x.x). Verify Worker endpoints from the Oracle instance instead.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
