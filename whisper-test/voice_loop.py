from ttss import speak_text
from whisperr import listen_forever, set_mic_mute
from ollama_client import ask_ollama

def handle_user_text(text: str):
    print(f"👤 You: {text}")
    # Get LLM answer
    answer = ask_ollama(text)
    print(f"🤖 AI: {answer}")
    # Mute mic so we don't capture our own TTS
    set_mic_mute(True)
    try:
        # Force to "en" if you always want English TTS; else let it autodetect
        speak_text(answer)  # e.g., speak_text(answer, force_lang="en")
    finally:
        set_mic_mute(False)

if __name__ == "__main__":
    print("💡 Tip: wear headphones to avoid feedback.")
    listen_forever(handle_user_text)
