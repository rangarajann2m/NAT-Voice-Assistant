"""Check a fresh recording against the enrolled profile without executing commands."""
import io
import wave
import numpy as np
import sounddevice as sd
from speaker import Speaker, match_threshold

speaker = Speaker()
print("Press Enter, then speak a full sentence for 5 seconds.")
input()
rate = 16000
samples = sd.rec(5 * rate, samplerate=rate, channels=1, dtype="int16")
print("Recording...")
sd.wait()
buffer = io.BytesIO()
with wave.open(buffer, "wb") as wav:
    wav.setnchannels(1)
    wav.setsampwidth(2)
    wav.setframerate(rate)
    wav.writeframes(np.asarray(samples, dtype="<i2").tobytes())
accepted, score = speaker.verify(buffer.getvalue(), match_threshold())
print(f"Similarity: {score:.3f} | Threshold: {match_threshold():.3f}")
print("Accepted" if accepted else "Rejected")
