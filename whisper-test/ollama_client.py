import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"  # change to what you pulled

SYSTEM_PROMPT = (
    "You are a concise, helpful assistant. "
    "Reply in the same language as the user's input when possible."
)

def ask_ollama(user_text: str, model: str = MODEL_NAME) -> str:
    """
    Calls Ollama's local API (non-streamed) and returns the response text.
    """
    try:
        payload = {
            "model": model,
            "prompt": f"{SYSTEM_PROMPT}\n\nUser: {user_text}\nAssistant:",
            "stream": False
        }
        r = requests.post(OLLAMA_URL, json=payload, timeout=120)
        r.raise_for_status()
        data = r.json()
        return (data.get("response") or "").strip()
    except Exception as e:
        return f"(Local model error: {e})"
