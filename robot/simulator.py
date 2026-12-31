import os
import time
import numpy as np
import pyttsx3
import speech_recognition as sr

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class NavelSimulator:

    def __init__(self, face=None):

        self.face = face
        self.input_mode = "voice"

        self.microphone_index = 1
        self.max_attempts = 3

        self.silence_threshold = 100

        self.listen_timeout = 5
        self.phrase_time_limit = 20

        self.recognizer = sr.Recognizer()

        self.recognizer.pause_threshold = 1.2
        self.recognizer.dynamic_energy_threshold = True

        self.client = OpenAI(
            api_key=os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
            timeout=30.0
        )

        self.whisper_model = "whisper-large-v3"

    def set_input_mode(self, mode):

        if mode not in ["voice", "keyboard"]:
            raise ValueError("Ungültiger Eingabemodus.")

        self.input_mode = mode

    def get_input_mode(self):

        return self.input_mode

    def set_emotion(self, emotion):

        if self.face:
            self.face.set_emotion(emotion)

    def get_input(self, prompt="Student: "):

        if self.input_mode == "voice":
            return self.listen()

        self.set_emotion("listening")

        try:
            return input(prompt).strip()

        finally:
            self.set_emotion("neutral")

    def speak(self, text, emotion="neutral"):

        print(f"Navel: {text}")

        self.set_emotion(emotion)

        engine = pyttsx3.init()

        engine.setProperty("rate", 150)
        engine.setProperty("volume", 1.0)

        for voice in engine.getProperty("voices"):

            if (
                "german" in voice.name.lower()
                or "deutsch" in voice.name.lower()
            ):
                engine.setProperty("voice", voice.id)
                break

        try:

            if self.face:
                self.face.set_speaking(True)

            engine.say(text)
            engine.runAndWait()

        finally:

            if self.face:
                self.face.set_speaking(False)

            engine.stop()

    def listen(self):

        if self.face:
            self.face.set_speaking(False)

        for attempt in range(self.max_attempts):

            try:

                time.sleep(0.3)

                with sr.Microphone(
                    device_index=self.microphone_index
                ) as source:

                    self.set_emotion("listening")

                    print("\nNavel hört zu ...")
                    print("Bitte jetzt sprechen!", flush=True)

                    audio = self.recognizer.listen(
                        source,
                        timeout=self.listen_timeout,
                        phrase_time_limit=self.phrase_time_limit
                    )

                self.set_emotion("thinking")

                samples = np.frombuffer(
                    audio.get_raw_data(convert_width=2),
                    dtype=np.int16
                ).astype(np.float32)

                rms = (
                    float(np.sqrt(np.mean(samples ** 2)))
                    if samples.size else 0.0
                )

                print("Audio energy:", round(rms, 2))

                if rms < self.silence_threshold:

                    print("Keine Sprache erkannt.")

                    if attempt < self.max_attempts - 1:

                        self.speak(
                            "Ich habe dich nicht gehört."
                        )

                    continue

                print("Sprache wird erkannt ...")

                transcription = (
                    self.client.audio.transcriptions.create(
                        file=("audio.wav", audio.get_wav_data()),
                        model=self.whisper_model,
                        language="de",
                        temperature=0
                    )
                )

                answer = transcription.text.strip()

                if answer:

                    print(f"Student: {answer}")

                    return answer

                if attempt < self.max_attempts - 1:

                    self.speak("Bitte noch einmal.")

            except sr.WaitTimeoutError:

                print(
                    f"Keine Sprache erkannt. "
                    f"Versuch {attempt + 1}/{self.max_attempts}"
                )

                if attempt < self.max_attempts - 1:

                    self.speak(
                        "Ich habe dich nicht gehört."
                    )

            except Exception as error:

                print(
                    f"Spracherkennungsfehler: "
                    f"{type(error).__name__}: {error}"
                )

                self.speak(
                    "Es gibt ein technisches Problem."
                )

                return ""

            finally:

                self.set_emotion("neutral")

        print("Maximale Anzahl der Versuche erreicht.")

        return ""