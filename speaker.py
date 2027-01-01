"""Local speaker verification. Enrollment is required before voice commands."""
import io
import os
from pathlib import Path
import wave
import numpy as np
from model_loader import load_encoder

DATA = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / ".local" / "share"))) / "NAT"
PROFILE = DATA / "voice_profile.npz"

class Speaker:
    def __init__(self):
        if not PROFILE.exists():
            raise RuntimeError("Voice profile missing. Run Enroll-Voice.bat first.")
        self.encoder = load_encoder()
        with np.load(PROFILE, allow_pickle=False) as profile:
            self.reference = profile["reference"]
        if self.reference.shape != (256,) or not np.isfinite(self.reference).all():
            raise RuntimeError("Invalid voice profile. Enroll again.")

    def verify(self, wav_bytes, threshold=0.75):
        from resemblyzer import preprocess_wav
        try:
            with wave.open(io.BytesIO(wav_bytes), "rb") as audio:
                if audio.getsampwidth() != 2:
                    return False, 0.0
                rate = audio.getframerate()
                channels = audio.getnchannels()
                samples = np.frombuffer(audio.readframes(audio.getnframes()), dtype=np.int16)
            if channels > 1:
                samples = samples.reshape(-1, channels).mean(axis=1)
            if len(samples) / rate < 0.45:
                return False, 0.0
            wav = preprocess_wav(samples.astype(np.float32) / 32768, source_sr=rate)
            if len(wav) < 4000:
                return False, 0.0
            embedding = self.encoder.embed_utterance(wav)
            score = float(np.dot(embedding, self.reference) /
                          (np.linalg.norm(embedding) * np.linalg.norm(self.reference)))
            return bool(np.isfinite(score) and score >= threshold), score
        except (ValueError, EOFError, wave.Error, RuntimeError):
            return False, 0.0

def enroll():
    import sounddevice as sd
    from resemblyzer import preprocess_wav
    encoder = load_encoder()
    rate = 16000
    embeddings = []
    print("NAT voice enrollment. Use your own voice in a quiet room.")
    print("Read a natural sentence for each recording. Each recording lasts 5 seconds.")
    for i in range(5):
        input(f"Press Enter to record sample {i+1}/5...")
        print("Recording now...", flush=True)
        samples = sd.rec(5 * rate, samplerate=rate, channels=1, dtype="float32")
        sd.wait()
        wav = preprocess_wav(samples.flatten(), source_sr=rate)
        if len(wav) < rate:
            print("Too little speech. Please record this sample again.")
            while len(wav) < rate:
                input("Press Enter to retry...")
                samples = sd.rec(5 * rate, samplerate=rate, channels=1, dtype="float32")
                sd.wait()
                wav = preprocess_wav(samples.flatten(), source_sr=rate)
        embeddings.append(encoder.embed_utterance(wav))
    reference = np.mean(embeddings, axis=0)
    reference /= np.linalg.norm(reference)
    DATA.mkdir(parents=True, exist_ok=True)
    np.savez(PROFILE, reference=reference)
    print("Voice profile saved locally. Raw recordings were not saved.")

if __name__ == "__main__":
    enroll()

def match_threshold():
    import json
    try:
        config = json.loads((Path(__file__).resolve().parent / "config.json").read_text(encoding="utf-8"))
        threshold = float(config["speaker_threshold"])
        if not 0.5 <= threshold <= 1.0:
            raise ValueError("Threshold must be between 0.5 and 1.0")
        return threshold
    except (OSError, KeyError, ValueError):
        # Invalid configuration must never silently weaken verification.
        return 1.0
