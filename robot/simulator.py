
import pyttsx3
import speech_recognition as sr


class NavelSimulator:

    def __init__(self, face=None):

        self.face = face
        self.input_mode = "voice"

        self.recognizer = sr.Recognizer()

        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 1.0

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
            return (self.listen() or "").strip()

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

        self.set_emotion("listening")

        try:

            with sr.Microphone() as source:

                print("Mikrofon wird vorbereitet ...")

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=1
                )

                print("Navel hört zu. Bitte sprechen!")

                audio = self.recognizer.listen(
                    source,
                    timeout=10,
                    phrase_time_limit=15
                )

            self.set_emotion("thinking")

            print("Antwort wird erkannt ...")

            answer = self.recognizer.recognize_google(
                audio,
                language="de-DE"
            )

            print(f"Student: {answer}")

            return answer.strip()

        except sr.WaitTimeoutError:

            print("Fehler: WaitTimeoutError")

            self.speak(
                "Ich habe nichts gehört."
            )

        except sr.UnknownValueError:

            print("Fehler: UnknownValueError")

            self.speak(
                "Entschuldigung, ich habe dich nicht verstanden."
            )

        except sr.RequestError as error:

            print(f"Fehler: RequestError: {error}")

        except Exception as error:

            print(
                f"Fehler: {type(error).__name__}: {error}"
            )

        finally:

            self.set_emotion("neutral")

        self.speak(
            "Bitte gib deine Antwort ein."
        )

        self.set_emotion("listening")

        try:

            return input("Student: ").strip()

        finally:

            self.set_emotion("neutral")
