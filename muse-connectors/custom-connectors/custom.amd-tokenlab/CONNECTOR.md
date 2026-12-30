# AMD Token Lab

- `custom.amd-tokenlab` connects Muse to AMD Token Lab, an OpenAI-compatible API for open models served on AMD Instinct and Radeon GPUs. It authenticates with the registered `api_key` credential and calls only `api.tokenlab.amd.com`.

- The helper is `~/workspace/custom-connectors/custom.amd-tokenlab/bin/tokenlab.py`. It lists models and sends one-turn chat completions.

- Token Lab is a beta. New accounts start with 5 points valid for 30 days from key creation, points do not reset daily, and the rate limit is 30 requests per minute per key, per the official page checked on 2026-12-27. Larger models deduct more points per token.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "amd-tokenlab",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["api.tokenlab.amd.com"]
}
```

- Before the first change in a conversation, prove access with a harmless read:

```text
python3 ~/workspace/custom-connectors/custom.amd-tokenlab/bin/tokenlab.py models
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## List models

- Read the model catalog with `GET /v1/models`. Verified on 2026-12-27, returning 14 models.

```text
python3 ~/workspace/custom-connectors/custom.amd-tokenlab/bin/tokenlab.py models
```

- The output gives `count` and a `models` list with `id` and `owned_by`. Model ids are case-sensitive, for example `DeepSeek-V4.1-Flash`, `GLM-5.3-Flash`, `Qwen3.8-27B` and `Gemma-4-31B-IT`. The catalog changes as AMD adds models, so list again instead of trusting a saved list.

## Send a chat completion

- Send one user turn with `POST /v1/chat/completions`. This spends points, so keep test prompts and `--max-tokens` small.

```text
python3 ~/workspace/custom-connectors/custom.amd-tokenlab/bin/tokenlab.py chat --model Gemma-4-31B-IT --prompt "Reply with exactly: OK" --max-tokens 16
```

- The output gives `model`, `reply`, `finish_reason`, `usage` and `cost` when the API returns them. The `cost` field reports points spent for the request.

- Status on 2026-12-27: not yet verified end to end. The first attempt against `Gemma-4-31B-IT` returned HTTP 503 `service_unavailable` from the model service, which shows the credential was accepted and the failure was server-side. A retry needs a fresh approval.

## Recover from errors

- HTTP 503 with code `service_unavailable` means the model service is temporarily unavailable. Wait and retry, or try another model id from the catalog.

- HTTP 429 means the points are used up or the per-minute rate limit was hit. Check the balance on the Token Lab page before retrying.

- HTTP 403 can mean the 30-day access period has ended. The user regenerates or extends the key on the Token Lab page, then reconnects the credential.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- The helper covers model listing and one-turn chat only. Streaming, tool calls, image input and the Anthropic-style endpoint are untested.

- Points are a one-time 30-day allowance, not a renewable free tier. Do not treat this connector as a permanent backend.

- The key comes from an AMD AI Developer Program global account. The China site account does not work here.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
