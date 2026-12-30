# Cloudflare Workers AI

- Free allocation: 10,000 Neurons/day, resets 00:00 UTC (08:00 Beijing), hard stop, no card charge on Workers Free. Verified against official pricing page 2026-12-26.
- Account id: `1587442f013844789b1742859aa0fdc2` (identifier, not secret).
- Credential: reuses registered `custom.cloudflare-workers` (bearer, api.cloudflare.com). No real key on disk or in chat.
- Helper: `~/workspace/custom-connectors/custom.workers-ai/bin/workers_ai.py` (`verify` / `models` / `chat <prompt> [model]`).
- OpenAI-compatible endpoint: `https://api.cloudflare.com/client/v4/accounts/1587442f013844789b1742859aa0fdc2/ai/v1/chat/completions`
- Default model: `@cf/qwen/qwen3-30b-a3b-fp8` (output 30,475 Neurons/M tokens ≈ 328k output tokens/day if all budget spent there). Cheaper: `@cf/meta/llama-3.1-8b-instruct-fp8-fast`.

## Permission status (2026-12-27 test, after Li added Workers AI Edit)
- Chat verified: `workers_ai.py chat "Reply with exactly: OK" "@cf/meta/llama-3.1-8b-instruct-fp8-fast"` → HTTP 200, reply "OK", usage.neurons ≈ 0.234.
- Models search verified: flux search returned flux-2-klein-9b, flux-1-schnell, flux-2-klein-4b, flux-2-dev (Text-to-Image).
- Image verified: `POST /ai/run/@cf/black-forest-labs/flux-2-klein-4b` requires multipart/form-data (JSON → HTTP 400 code 5006 "required properties ... 'multipart'"). Multipart with prompt/width/height → HTTP 200, JSON result.image base64 JPEG 1024×1024. Sample: `~/workspace/proactivity/2026-12-27-workers-ai/flux-test.jpg`.

## Horizon fallback
- `~/workspace/horizon/gemini_shim.py`: on Gemini HTTP 429/503, falls back to Workers AI chat completions (same credential surrogate). If fallback also fails, returns original Gemini error.
