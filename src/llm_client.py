import time
from google import genai
from google.genai import types
from src.config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_FALLBACK_MODEL

def _get_client() -> genai.Client:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing in .env")
    return genai.Client(api_key=GEMINI_API_KEY)

def generate_text(prompt: str, system_instruction: str | None = None, temperature: float = 0.2, json_mode: bool = False) -> str:
    client = _get_client()
    models = [m for m in [GEMINI_MODEL, GEMINI_FALLBACK_MODEL] if m]
    last_err = None
    for model_name in models:
        for attempt in range(2):
            try:
                cfg = types.GenerateContentConfig(
                    temperature=temperature,
                    system_instruction=system_instruction,
                    response_mime_type="application/json" if json_mode else "text/plain",
                )
                resp = client.models.generate_content(model=model_name, contents=prompt, config=cfg)
                text = (resp.text or "").strip()
                if text:
                    return text
            except Exception as exc:
                last_err = exc
                msg = str(exc)
                if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                break
    raise RuntimeError(f"LLM generation failed across models {models}: {last_err}")
