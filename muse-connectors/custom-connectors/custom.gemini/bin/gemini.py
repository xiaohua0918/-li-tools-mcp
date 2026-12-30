#!/usr/bin/env python3
"""Gemini helper using the stored custom.gemini credential.

Commands:
  list_models                 List every model this API key can see.
  generate <model> <prompt>   Generate text with a model (default gemini-helium).
  tts <prompt> <outfile>      Synthesize speech with gemini-3.8-flash-tts, save WAV.
"""
import base64
import json
import struct
import sys
import urllib.request
import urllib.error

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import (
    read_json_response,
    url_with_surrogate_query_param,
)

BASE = "https://generativelanguage.googleapis.com"
ALLOWED = ["generativelanguage.googleapis.com"]
CRED = "custom.gemini"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def _url(path):
    return url_with_surrogate_query_param(
        BASE + path, CRED, allowed_hosts=ALLOWED
    )


def get(path):
    request = urllib.request.Request(_url(path))
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=60) as response:
        return read_json_response(response)


def post(path, body):
    data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        _url(path), data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=120) as response:
        return read_json_response(response)


def cmd_list_models():
    models = []
    page_token = None
    while True:
        path = "/v1beta/models?pageSize=100"
        if page_token:
            path += "&pageToken=" + page_token
        data = get(path)
        models.extend(data.get("models", []))
        page_token = data.get("nextPageToken")
        if not page_token:
            break
    print(json.dumps({"count": len(models), "models": models}, indent=2, ensure_ascii=False))


def cmd_generate(model, prompt):
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    data = post(f"/v1beta/models/{model}:generateContent", body)
    text = ""
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            text += part.get("text", "")
    usage = data.get("usageMetadata", {})
    print(json.dumps({"model": model, "text": text, "usage": usage}, indent=2, ensure_ascii=False))


def cmd_tts(prompt, outfile):
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Kore"}}},
        },
    }
    data = post("/v1beta/models/gemini-3.8-flash-tts:generateContent", body)
    audio_b64 = ""
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if "inlineData" in part:
                audio_b64 = part["inlineData"]["data"]
    if not audio_b64:
        print(json.dumps({"error": "no audio returned", "raw": data}, indent=2, ensure_ascii=False))
        return 1
    pcm = base64.b64decode(audio_b64)
    # Gemini TTS returns raw 16-bit PCM at 24kHz mono; wrap in a WAV header.
    header = b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack(
        "<IHHIIHH", 16, 1, 1, 24000, 48000, 2, 16
    ) + b"data" + struct.pack("<I", len(pcm))
    with open(outfile, "wb") as f:
        f.write(header + pcm)
    print(json.dumps({"outfile": outfile, "bytes": len(pcm)}, indent=2))
    return 0


def main():
    if len(sys.argv) < 2:
        print("usage: gemini.py <list_models|generate|tts> [args]", file=sys.stderr)
        return 2
    cmd = sys.argv[1]
    if cmd == "list_models":
        cmd_list_models()
        return 0
    if cmd == "generate":
        model = sys.argv[2] if len(sys.argv) > 2 else "gemini-helium"
        prompt = sys.argv[3] if len(sys.argv) > 3 else "Say hello in one short sentence."
        cmd_generate(model, prompt)
        return 0
    if cmd == "tts":
        prompt = sys.argv[2] if len(sys.argv) > 2 else "Hello, this is a test."
        outfile = sys.argv[3] if len(sys.argv) > 3 else "/tmp/gemini-tts.wav"
        return cmd_tts(prompt, outfile)
    print(f"unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
