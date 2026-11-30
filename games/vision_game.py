
import cv2

from ai.ai_engine import AIEngine
from vision.object_detector import ObjectDetector


class VisionGame:

    def __init__(self, navel):

        self.navel = navel
        self.ai = AIEngine()
        self.detector = ObjectDetector()

    def scan_objects(self):

        camera = cv2.VideoCapture(0)

        if not camera.isOpened():

            camera.release()
            return []

        selected_objects = []

        print("Zeige einen Gegenstand.")
        print("SPACE = Bestätigen | Q = Beenden")

        try:

            while True:

                success, frame = camera.read()

                if not success:
                    break

                objects, annotated_frame = (
                    self.detector.detect(frame)
                )

                cv2.imshow(
                    "Navel - Was siehst du?",
                    annotated_frame
                )

                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break

                if key == 32 and objects:

                    selected_objects = objects.copy()
                    break

        finally:

            camera.release()
            cv2.destroyAllWindows()

        return selected_objects

    def play(self):

        self.navel.speak(
            "Willkommen bei Was siehst du!",
            emotion="happy"
        )

        print("A1 | A2 | B1 | B2 | C1")

        level = input(
            "Sprachniveau: "
        ).strip().upper()

        if level not in ["A1", "A2", "B1", "B2", "C1"]:
            level = "B1"

        while True:

            self.navel.speak(
                "Zeige mir einen Gegenstand und "
                "drücke die Leertaste."
            )

            objects = self.scan_objects()

            if not objects:

                self.navel.speak(
                    "Das Kameraspiel wurde beendet."
                )

                return

            print("Erkannte Objekte:", objects)

            history = [
                {
                    "role": "system",
                    "content": f"""
                    Du bist Navel, ein freundlicher
                    Deutschlernroboter.

                    Sprachniveau: {level}

                    Erkannte Gegenstände: {objects}

                    Erstelle interaktive Deutschübungen
                    mit diesen Gegenständen.

                    Variiere zwischen:
                    - Artikel
                    - Wortschatz
                    - Plural
                    - Satzbildung
                    - Grammatik
                    - Beschreibung
                    - Alltagsdialogen

                    Stelle nur eine Frage gleichzeitig.
                    Bewerte jede Antwort freundlich.
                    Akzeptiere alternative richtige Antworten.
                    Erkläre Fehler kurz.
                    Vermeide Wiederholungen.
                    Verwende nur erkannte Gegenstände
                    als Grundlage der Übungen.

                    Antworte auf Deutsch.
                    Verwende kurze Sätze.
                    Kein Markdown.
                    """
                },
                {
                    "role": "user",
                    "content": "Beginne mit einer Übung."
                }
            ]

            while True:

                if self.navel.face:
                    self.navel.face.set_emotion("thinking")

                try:

                    response = (
                        self.ai.client.chat.completions.create(
                            model=self.ai.model,
                            messages=history,
                            max_completion_tokens=2048
                        )
                    )

                    message = (
                        response.choices[0].message.content
                    )

                    if not message:
                        raise ValueError("Leere KI-Antwort.")

                except Exception as error:

                    print("KI-Fehler:", error)

                    self.navel.speak(
                        "Die KI ist momentan nicht verfügbar."
                    )

                    return

                history.append({
                    "role": "assistant",
                    "content": message
                })

                self.navel.speak(message)

                if self.navel.face:
                    self.navel.face.set_emotion("listening")

                answer = input(
                    "Student (Neu / Tipp / Stop): "
                ).strip()

                while not answer:

                    answer = input("Student: ").strip()

                if answer.lower() in [
                    "stop", "exit", "beenden"
                ]:

                    self.navel.speak(
                        "Vielen Dank fürs Mitspielen!",
                        emotion="happy"
                    )

                    return

                if answer.lower() == "neu":
                    break

                history.append({
                    "role": "user",
                    "content": answer
                })


if __name__ == "__main__":

    from robot.simulator import NavelSimulator

    navel = NavelSimulator()

    game = VisionGame(navel)

    game.play()
