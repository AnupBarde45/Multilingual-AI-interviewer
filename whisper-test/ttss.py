from gtts import gTTS
from langdetect import detect
from io import BytesIO
from pydub import AudioSegment
import pygame

# Initialize pygame mixer once
pygame.mixer.init()

def speak_text(text, chunk_size=500, force_lang=None):
    """
    Speak text in-memory (no files). Splits long text into chunks.
    force_lang: set like "en" if you want to skip detect() for every chunk.
    """
    try:
        start = 0
        while start < len(text):
            chunk = text[start:start+chunk_size]
            start += chunk_size

            lang = force_lang or _safe_detect(chunk)
            # Generate MP3 in RAM
            mp3_fp = BytesIO()
            gTTS(text=chunk, lang=lang).write_to_fp(mp3_fp)
            mp3_fp.seek(0)

            # Convert to WAV in RAM for pygame
            wav_fp = BytesIO()
            AudioSegment.from_file(mp3_fp, format="mp3").export(wav_fp, format="wav")
            wav_fp.seek(0)

            pygame.mixer.music.load(wav_fp)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(20)
            del mp3_fp, wav_fp
    except Exception as e:
        print(f"TTS Error: {e}")

def _safe_detect(text):
    t = text.strip()
    if not t:
        return "en"
    try:
        return detect(t)
    except Exception:
        return "en"

# Optional standalone test
if __name__ == "__main__":
    while True:
        x = input("Say: ").strip()
        if x.lower() == "exit":
            break
        speak_text(x)
