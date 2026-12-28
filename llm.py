"""Tiny Gemini wrapper. No key means the app runs in offline demo mode."""
import json
import os
import re
from pathlib import Path

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
_KEY = re.compile(r"""^\s*(?:export\s+)?(?:GEMINI|GOOGLE)_API_KEY\s*[=:]\s*["']?([^\s"';]+)""", re.M | re.I)


def find_key() -> str | None:
    """GEMINI_API_KEY from Streamlit secrets (Streamlit Cloud), the environment, or a
    git-ignored .env next to this file. Visitors never type a key."""
    try:
        import streamlit as st
        key = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
        if key:
            return str(key)
    except Exception:  # no secrets file, or not running inside Streamlit
        pass
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if key:
        return key
    env = Path(__file__).parent / ".env"
    if env.is_file():
        match = _KEY.search(env.read_text(encoding="utf-8-sig"))
        if match:
            return match.group(1)
    return None


def ask_json(system: str, prompt: str, key: str, temperature: float = 0.4):
    """One Gemini call that must return JSON. Raises on bad JSON so the UI can show an error."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=key)
    response = _with_retry(lambda: client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system,
            temperature=temperature,
            response_mime_type="application/json",
        ),
    ))
    return json.loads(response.text)


def _with_retry(call, tries: int = 4):
    """Retry busy-model (503) and rate-limit (429) errors with backoff."""
    import time
    for attempt in range(tries):
        try:
            return call()
        except Exception as exc:
            if attempt == tries - 1 or getattr(exc, "code", None) not in (429, 500, 503):
                raise
            time.sleep(2 ** attempt * 2)
