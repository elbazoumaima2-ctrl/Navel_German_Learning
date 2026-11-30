
import pyttsx3
import speech_recognition as sr


class NavelSimulator:

    def __init__(self, face=None):

        self.face = face
        self.recognizer = sr.Recognizer()

        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 1.0

    def speak(self, text, emotion="neutral"):

        print(f"Navel: {text}")

        if self.face:
            self.face.set_emotion(emotion)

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

            # Activate mouth animation

            if self.face:
                self.face.set_speaking(True)

            engine.say(text)
            engine.runAndWait()

        finally:

            # Stop mouth animation

            if self.face:
                self.face.set_speaking(False)

            engine.stop()

    def listen(self):

        if self.face:
            self.face.set_speaking(False)
            self.face.set_emotion("listening")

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

            if self.face:
                self.face.set_emotion("thinking")

            print("Antwort wird erkannt ...")

            answer = self.recognizer.recognize_google(
                audio,
                language="de-DE"
            )

            print(f"Student: {answer}")

            return answer

        except sr.WaitTimeoutError:

            print("Fehler: WaitTimeoutError")

            self.speak("Ich habe nichts gehört.")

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

        self.speak("Bitte gib deine Antwort ein.")

        if self.face:
            self.face.set_emotion("listening")

        return input("Student: ")
