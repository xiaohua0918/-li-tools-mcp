# ModelScope

- `custom.modelscope` connects Muse to ModelScope model APIs. It authenticates with the registered `api_key` credential, an access token the user created under personal homepage, settings, access tokens.

- The helper is `~/workspace/custom-connectors/custom.modelscope/bin/modelscope.py`. It lists models and sends chat completions, printing one JSON line each time.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "modelscope",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["api-inference.modelscope.cn", "studio-amd-dev-llm-gateway.api-inference.modelscope.net"]
}
```

- Prove access with a harmless read:

```text
python3 ~/workspace/custom-connectors/custom.modelscope/bin/modelscope.py models
```

- That read returned HTTP 200 with 30 model ids on 2026-12-24.

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Chat through the AMD gateway

- Send chat completions through the AMD LLM gateway. The verified model is `glm-5.3-flash`, which replied correctly on 2026-12-24.

```text
python3 ~/workspace/custom-connectors/custom.modelscope/bin/modelscope.py chat glm-5.3-flash "prompt"
```

- Output is one JSON line with `status` and `reply`, truncated to 2000 characters.

- The general `api-inference.modelscope.cn` chat endpoint returned HTTP 400 with "has no provider supported" for Qwen, DeepSeek and MiniMax model ids on 2026-12-24. Prefer the AMD gateway until that changes.

## Recover from errors

- HTTP 400 with "has no provider supported" means that model has no serving provider on that endpoint. Switch endpoint or model instead of retrying unchanged.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- Model API calls consume magicube balance after the initial free calls. Daily login grants 200, and one call costs about 1.

- The free Notebook instances must not be remotely controlled. This connector covers model APIs only.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
