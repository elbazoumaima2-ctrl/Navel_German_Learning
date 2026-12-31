import os

import pyaudio
import speech_recognition as sr

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class NavelMicrophone:

    def __init__(self):
        self.device = "default"
        self.sample_rate = 48000
        self.channels = 1

        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 1.2
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.phrase_threshold = 0.2

        self.max_attempts = 3
        self.listen_timeout = 5
        self.phrase_time_limit = 20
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
            info = p.get_host_api_info_by_type(pyaudio.paALSA)
            for i in range(info["deviceCount"]):
                device = p.get_device_info_by_host_api_device_index(
                    info["index"], i
                )
                if (
                    device["name"] == self.device
                    and device["maxInputChannels"] > 0
                ):
                    print("Navel Mikrofon:", device["name"])
                    return int(device["index"])
            raise ValueError(
                f"ALSA capture device '{self.device}' does not exist."
            )
        finally:
            p.terminate()

    def listen(self):
        try:
            device_index = self.get_audio_device_index()
            calibrated = False

            for attempt in range(self.max_attempts):
                try:
                    with sr.Microphone(
                        device_index=device_index,
                        sample_rate=self.sample_rate
                    ) as source:
                        if not calibrated:
                            self.recognizer.adjust_for_ambient_noise(
                                source, duration=0.5
                            )
                            calibrated = True

                        print("\nNavel hört zu ...")
                        print("Bitte jetzt sprechen!", flush=True)

                        audio = self.recognizer.listen(
                            source,
                            timeout=self.listen_timeout,
                            phrase_time_limit=self.phrase_time_limit
                        )

                    # Release the microphone before the network request.
                    print("Sprache wird erkannt ...")
                    wav_data = audio.get_wav_data(
                        convert_rate=16000,
                        convert_width=2
                    )
                    transcription = self.client.audio.transcriptions.create(
                        file=("audio.wav", wav_data),
                        model=self.whisper_model,
                        language="de",
                        temperature=0
                    )
                    text = (transcription.text or "").strip()
                    if text:
                        print("Student:", text)
                        return text
                    print("Keine Sprache erkannt.")

                except sr.WaitTimeoutError:
                    print(
                        f"Keine Sprache erkannt. Versuch "
                        f"{attempt + 1}/{self.max_attempts}"
                    )

            print("Maximale Anzahl der Versuche erreicht.")

        except Exception as error:
            print("Navel Mikrofonfehler:", type(error).__name__, error)

        # The application decides how to prompt the student again.
        return ""
