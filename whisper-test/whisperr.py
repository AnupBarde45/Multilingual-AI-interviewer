import queue
import json
import sounddevice as sd
import numpy as np  # for volume check
from vosk import Model, KaldiRecognizer

# ------------------------
# CONFIG
# ------------------------
VOSK_MODEL_PATH = "vosk/vosk/"  # change this to your actual model folder
SAMPLE_RATE = 16000
BLOCK_SIZE = 8000  # about 0.5 sec per block
VOLUME_THRESHOLD = 100  # adjust this based on environment noise

# Mic mute flag to avoid capturing TTS audio
_MUTE_MIC = False

def set_mic_mute(flag: bool):
    global _MUTE_MIC
    _MUTE_MIC = flag

def listen_forever(on_final_text):
    """
    Starts the mic, yields partials to console, and calls on_final_text(text)
    when a final utterance is ready.
    """
    print("Loading Vosk model...")
    model = Model(VOSK_MODEL_PATH)
    rec = KaldiRecognizer(model, SAMPLE_RATE)
    rec.SetWords(True)

    audio_q = queue.Queue()

    def audio_callback(indata, frames, time_info, status):
        if status:
            print(status)
        if _MUTE_MIC:
            return

        # Volume check to ignore silence
        volume = np.linalg.norm(indata) * 1000
        if volume > VOLUME_THRESHOLD:
            audio_q.put(bytes(indata))

    with sd.RawInputStream(samplerate=SAMPLE_RATE,
                           blocksize=BLOCK_SIZE,
                           dtype='int16',
                           channels=1,
                           callback=audio_callback):
        print("🎤 Listening... Speak into the mic (Ctrl+C to exit).")
        partial = ""
        try:
            while True:
                data = audio_q.get()
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    text = (result.get("text") or "").strip()
                    if text:
                        print(f"✅ Final: {text}")
                        on_final_text(text)
                        partial = ""
                else:
                    p = json.loads(rec.PartialResult()).get("partial", "")
                    if p and p != partial:
                        partial = p
                        print(f"… {partial}")
        except KeyboardInterrupt:
            print("\nStopped.")

# Optional standalone test
if __name__ == "__main__":
    def _printer(t):
        print("[CALLBACK]", t)
    listen_forever(_printer)
