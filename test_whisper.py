import os
import numpy as np
import speech_recognition as sr

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

recognizer = sr.Recognizer()

try:
    with sr.Microphone(device_index=1) as source:

        print("Mikrofon ist bereit.")
        print("Sprich jetzt!", flush=True)

        audio = recognizer.record(source, duration=5)

    print("Aufnahme beendet.")

    # Convert audio into numerical samples
    samples = np.frombuffer(
        audio.get_raw_data(convert_width=2),
        dtype=np.int16
    ).astype(np.float32)

    # Measure audio energy
    rms = np.sqrt(np.mean(samples ** 2))

    print("Audio energy:", round(rms, 2))

    # Check for silence
    if rms < 100:
        print("Keine Sprache erkannt.")
        print("Whisper was not called.")

    else:
        print("Whisper is processing your voice...")

        transcription = client.audio.transcriptions.create(
            file=("audio.wav", audio.get_wav_data()),
            model="whisper-large-v3",
            language="de",
            temperature=0
        )

        print("Recognized text:", transcription.text)

except Exception as error:
    print("ERROR:", error)