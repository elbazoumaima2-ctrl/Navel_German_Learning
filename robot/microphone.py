import os

import pyaudio
import speech_recognition as sr

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


class NavelMicrophone:

    def __init__(self):

        # Official Navel audio configuration
        self.device = "default"
        self.sample_rate = 48000
        self.channels = 1

        # Speech detection configuration
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 1.0
        self.recognizer.dynamic_energy_threshold = True

        self.max_attempts = 3

        # Whisper speech recognition
        self.whisper_model = "whisper-large-v3"

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:

            raise ValueError("GROQ_API_KEY fehlt.")

        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            timeout=30.0
        )

    def get_audio_device_index(self):

        p = pyaudio.PyAudio()

        try:

            info = p.get_host_api_info_by_type(
                pyaudio.paALSA
            )

            for i in range(info["deviceCount"]):

                device = (
                    p.get_device_info_by_host_api_device_index(
                        info["index"],
                        i
                    )
                )

                if (
                    device["name"] == self.device
                    and device["maxInputChannels"] > 0
                ):

                    print(
                        "Navel Mikrofon:",
                        device["name"]
                    )

                    return int(device["index"])

            raise ValueError(
                f"ALSA capture device "
                f"'{self.device}' does not exist."
            )

        finally:

            p.terminate()

    def listen(self):

        for attempt in range(self.max_attempts):

            try:

                device_index = (
                    self.get_audio_device_index()
                )

                # Open one microphone stream at a time
                with sr.Microphone(
                    device_index=device_index,
                    sample_rate=self.sample_rate
                ) as source:

                    self.recognizer.adjust_for_ambient_noise(
                        source,
                        duration=0.5
                    )

                    print("\nNavel hört zu ...")

                    print(
                        "Bitte jetzt sprechen!",
                        flush=True
                    )

                    audio = self.recognizer.listen(
                        source,
                        timeout=8,
                        phrase_time_limit=20
                    )

                # Microphone stream is now closed

                print("Sprache wird erkannt ...")

                wav_data = audio.get_wav_data(
                    convert_rate=16000,
                    convert_width=2
                )

                transcription = (
                    self.client.audio.transcriptions.create(
                        file=("audio.wav", wav_data),
                        model=self.whisper_model,
                        language="de",
                        temperature=0
                    )
                )

                text = transcription.text.strip()

                if text:

                    print("Student:", text)

                    return text

                print("Keine Sprache erkannt.")

            except sr.WaitTimeoutError:

                print(
                    f"Keine Sprache erkannt. "
                    f"Versuch {attempt + 1}/"
                    f"{self.max_attempts}"
                )

            except Exception as error:

                print(
                    "Navel Mikrofonfehler:",
                    type(error).__name__,
                    error
                )

                return ""

        return ""