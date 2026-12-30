# Kaggle

- `custom.kaggle` connects Muse to the Kaggle REST API at `www.kaggle.com`. It authenticates with the registered `api_key` credential, a `KGAT_` token the user generated under Settings, API on kaggle.com.

- The helper is `~/workspace/custom-connectors/custom.kaggle/bin/kaggle.py`. It performs authenticated GET requests under `/api/v1/` and prints one JSON line.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "kaggle",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["www.kaggle.com"]
}
```

- Prove access with a harmless read before the first change in a conversation:

```text
python3 ~/workspace/custom-connectors/custom.kaggle/bin/kaggle.py get "/api/v1/kernels/list?pageSize=1"
```

- That read returned HTTP 200 with one kernel record on 2026-12-24. The `mine=true` parameter returned HTTP 400, so do not use it.

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Read API paths

- Use the helper for read-only Kaggle API paths such as kernel, dataset and competition lists.

```text
python3 ~/workspace/custom-connectors/custom.kaggle/bin/kaggle.py get "/api/v1/kernels/list?pageSize=1"
```

- Output is one JSON line with `status` and `data`, truncated to 4000 characters to save context.

## Recover from errors

- HTTP 400 means a bad parameter. Remove the parameter and retry once.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- Write operations such as pushing a kernel are untested. Extend the helper only when a task needs one, and verify with a read first.

- Free GPU quota is about 30 hours per week on dual T4, resetting Saturday 00:00 UTC. Sessions bill by session length, so stop sessions when work ends.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
