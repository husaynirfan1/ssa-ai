# app/services/fireworks_api.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()

FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY")
if not FIREWORKS_API_KEY:
    raise ValueError("FIREWORKS_API_KEY not found in environment")

FIREWORKS_API_URL = "https://api.fireworks.ai/inference/v1/chat/completions"

def query_fireworks(prompt: str, system_prompt: str = "You are a simulator support assistant."):
    headers = {
        "Authorization": f"Bearer {FIREWORKS_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        # adjust model name to one valid on your account if needed
        "model": "accounts/fireworks/models/gpt-oss-120b",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,
        "max_tokens": 600
    }

    resp = requests.post(FIREWORKS_API_URL, headers=headers, json=payload)
    print(f"[Fireworks status] {resp.status_code}")
    print(f"[Fireworks raw] {resp.text[:500]}")  # truncated log

    resp.raise_for_status()
    data = resp.json()

    # defensive parsing — handle either chat-style or older completion formats
    # prefer chat-style structure: choices[0].message.content
    choice = None
    if isinstance(data, dict):
        choices = data.get("choices") or []
        if choices:
            first = choices[0]
            # chat style
            if isinstance(first.get("message"), dict) and first["message"].get("content"):
                choice = first["message"]["content"]
            # fallback to text field
            elif first.get("text"):
                choice = first["text"]
            elif first.get("message") and isinstance(first["message"], str):
                choice = first["message"]
    if not choice:
        raise RuntimeError("No assistant content found in Fireworks response")

    return choice.strip()
