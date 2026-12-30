# Gemini

- `custom.gemini` connects Muse to the Google Gemini Developer API. It authenticates with the registered `api_key` credential and calls only `generativelanguage.googleapis.com`.

- Helpers live in `~/workspace/custom-connectors/custom.gemini/bin/`. `gemini.py` lists models, generates text and synthesizes speech.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect. The placement cannot be read back later:

```json
{
  "provider": "gemini",
  "auth_scheme": "api_key",
  "placement": "query_param:key",
  "api_hosts": ["generativelanguage.googleapis.com"]
}
```

- The API key comes from Google AI Studio at aistudio.google.com/apikey. The user creates it there. Mainland China cannot open AI Studio directly, so the user opens it through a proxy.

- Before the first change in a conversation, prove access with a harmless read:

```text
python3 ~/workspace/custom-connectors/custom.gemini/bin/gemini.py list_models
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## List models

- Lists every model this API key can see, with pagination handled inside the helper. Verified 2026-12-21: 75 models, including gemini-helium, gemini-4-helium and gemini-4-hydrogen. Listing a model does not mean the free tier covers it.

```text
python3 ~/workspace/custom-connectors/custom.gemini/bin/gemini.py list_models
```

- Output is JSON with `count` and `models`, each carrying `name` and `supportedGenerationMethods`.

## Generate text

- Sends one prompt to a model and prints its reply plus token usage. Defaults to gemini-helium. Verified 2026-12-21: gemini-helium returned a reply on the free tier (first attempt 503, retry succeeded).

```text
python3 ~/workspace/custom-connectors/custom.gemini/bin/gemini.py generate gemini-helium "prompt text"
```

- A 503 from Google on generateContent is usually transient overload. Retry once before treating it as a failure.

## Synthesize speech

- Sends text to gemini-3.8-flash-tts and saves a 24kHz mono WAV file. Gemini returns raw 16-bit PCM, and the helper wraps it in a WAV header. Verified 2026-11-29: a Chinese prompt produced a valid WAV file.

```text
python3 ~/workspace/custom-connectors/custom.gemini/bin/gemini.py tts "text to speak" /tmp/out.wav
```

## Recover from errors

- 401 or 403 means the key is wrong, revoked or placed where the API does not read it. Check the request carried the credential, then reconnect with the details above.

- 429 means the free tier rate limit is hit. Wait and retry later. Do not hammer the API.

- 503 means Google is temporarily overloaded. Retry once after a short wait.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- Free tier covers gemini-helium for text (input, output and context caching free of charge, per the official pricing page checked 2026-12-21) and gemini-3.8-flash-tts for speech. Grounding is not available on the free tier. Gemini 4 Carbon, Argon and Neon are paid only, and image models including Nano Banana 2.1 are paid only.

- Free tier content is used by Google to improve its products.

- The VM egress proxy is flaky in bursts. A first request can time out in the proxy tunnel while a retry succeeds, so retry once on a timeout before reporting a failure.

- Image generation is untested through this connector.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
