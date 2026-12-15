
import speech_recognition as sr


class NavelMicrophone:

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 1.0

    def listen(self):
        try:
            with sr.Microphone(sample_rate=48000) as source:
                print("Navel hört zu ...")

                self.recognizer.adjust_for_ambient_noise(
                    source, duration=0.5
                )

                audio = self.recognizer.listen(
                    source,
                    timeout=8,
                    phrase_time_limit=20
                )

            text = self.recognizer.recognize_google(
                audio, language="de-DE"
            )

            print("Student:", text)
            return text.strip()

        except (
            sr.WaitTimeoutError,
            sr.UnknownValueError,
            sr.RequestError,
            OSError,
            AttributeError
        ) as error:
            print("Mikrofonfehler:", error)
            return input("Student: ").strip()
