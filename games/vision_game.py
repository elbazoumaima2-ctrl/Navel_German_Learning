
import cv2

from ai.ai_engine import AIEngine
from vision.object_detector import ObjectDetector


class VisionGame:

    def __init__(self, navel, session, physical=False):

        self.navel = navel
        self.session = session
        self.physical = physical

        self.ai = AIEngine()
        self.detector = ObjectDetector()

    def set_emotion(self, emotion):

        self.navel.set_emotion(emotion)

    def listen(self):

        return self.navel.get_input(
            "Student (Neu / Tipp / Stop): "
        )

    def wait_until_ready(self):

        while True:

            answer = self.listen()
            command = answer.lower().strip(" .!?")

            if command in [
                "stop", "stopp", "exit", "beenden"
            ]:

                return False

            if command in [
                "bereit",
                "ja",
                "fertig",
                "ich bin bereit",
                "jetzt",
                "los"
            ]:

                return True

            self.navel.speak(
                "Bitte sage Bereit oder Stopp."
            )

    def scan_objects_pc(self):

        camera = cv2.VideoCapture(0)

        if not camera.isOpened():

            camera.release()

            self.navel.speak(
                "Ich konnte die Webcam nicht öffnen."
            )

            return []

        selected_objects = []

        try:

            # Voice-controlled camera

            if self.navel.get_input_mode() == "voice":

                for attempt in range(3):

                    self.navel.speak(
                        "Zeige mir einen Gegenstand. "
                        "Sage Bereit, wenn ich ihn ansehen soll."
                    )

                    if not self.wait_until_ready():

                        return []

                    self.set_emotion("thinking")

                    # Read several frames to obtain
                    # a recent camera image.

                    success = False
                    frame = None

                    for _ in range(5):

                        success, frame = camera.read()

                    if not success or frame is None:

                        self.navel.speak(
                            "Ich konnte kein Bild aufnehmen."
                        )

                        continue

                    objects, annotated_frame = (
                        self.detector.detect(
                            frame,
                            annotate=True
                        )
                    )

                    if objects:

                        selected_objects = objects.copy()

                        return selected_objects

                    self.navel.speak(
                        "Ich konnte keinen Gegenstand erkennen. "
                        "Versuchen wir es noch einmal."
                    )

            # Keyboard-controlled camera

            else:

                self.navel.speak(
                    "Zeige mir einen Gegenstand "
                    "und drücke die Leertaste."
                )

                print("Zeige einen Gegenstand.")
                print("SPACE = Bestätigen | Q = Beenden")

                while True:

                    success, frame = camera.read()

                    if not success:

                        break

                    objects, annotated_frame = (
                        self.detector.detect(
                            frame,
                            annotate=True
                        )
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

        except Exception as error:

            print("Kamerafehler:", error)

            self.navel.speak(
                "Die Kamera ist momentan nicht verfügbar."
            )

        finally:

            camera.release()
            cv2.destroyAllWindows()

        return selected_objects

    def scan_objects_navel(self):

        from robot.camera import NavelCamera

        camera = NavelCamera()

        for attempt in range(3):

            self.navel.speak(
                "Zeige mir einen Gegenstand. "
                "Sage oder schreibe Bereit, "
                "wenn ich ihn ansehen soll."
            )

            if not self.wait_until_ready():

                return []

            self.set_emotion("thinking")

            try:

                frame = camera.capture()

                if frame is None:

                    self.navel.speak(
                        "Ich konnte kein Kamerabild aufnehmen."
                    )

                    continue

                objects, _ = self.detector.detect(
                    frame,
                    annotate=False
                )

                if objects:

                    return objects

                self.navel.speak(
                    "Ich konnte keinen Gegenstand erkennen. "
                    "Versuchen wir es noch einmal."
                )

            except Exception as error:

                print("Kamerafehler:", error)

                self.navel.speak(
                    "Die Kamera ist momentan nicht verfügbar."
                )

                return []

        return []

    def scan_objects(self):

        if self.physical:

            return self.scan_objects_navel()

        return self.scan_objects_pc()

    def play(self):

        if not self.session.is_logged_in():

            self.navel.speak(
                "Bitte melde dich zuerst an."
            )

            return

        name = self.session.get_name()
        level = self.session.get_level()

        print("Eingabemodus:", self.navel.get_input_mode())

        self.navel.speak(
            f"Willkommen bei Was siehst du, {name}! "
            f"Dein aktuelles Deutschniveau ist {level}.",
            emotion="happy"
        )

        self.navel.speak(
            "Du kannst jederzeit Tipp sagen, "
            "wenn du Hilfe brauchst. "
            "Sage Neu für einen neuen Gegenstand "
            "oder Stopp, um das Spiel zu beenden."
        )

        while True:

            objects = self.scan_objects()

            if not objects:

                self.navel.speak(
                    "Das Kameraspiel wurde beendet."
                )

                self.set_emotion("neutral")

                return

            print("Erkannte Objekte:", objects)

            self.navel.speak(
                "Ich habe folgende Gegenstände erkannt: "
                + ", ".join(objects),
                emotion="happy"
            )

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
                    Gib Hinweise bei Bedarf.
                    Verwende nur erkannte Gegenstände
                    als Grundlage der Übungen.
                    Passe die Übungen an das Niveau an.
                    Frage nicht erneut nach dem Niveau.

                    Der Student kann mündlich antworten.
                    Berücksichtige mögliche Fehler der
                    automatischen Spracherkennung.

                    Formuliere Aufgaben so, dass sie
                    mündlich beantwortet werden können.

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

                self.set_emotion("thinking")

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

                    self.set_emotion("neutral")

                    return

                history.append({
                    "role": "assistant",
                    "content": message
                })

                self.navel.speak(message)

                self.set_emotion("listening")

                answer = self.listen()

                while not answer:

                    self.navel.speak(
                        "Kannst du das bitte wiederholen?"
                    )

                    answer = self.listen()

                command = answer.lower().strip(" .!?")

                if command in [
                    "stop", "stopp", "exit", "beenden"
                ]:

                    self.navel.speak(
                        f"Vielen Dank fürs Mitspielen, {name}!",
                        emotion="happy"
                    )

                    self.set_emotion("neutral")

                    return

                if command in [
                    "neu",
                    "neuer gegenstand",
                    "neues objekt",
                    "anderer gegenstand"
                ]:

                    self.navel.speak(
                        "Natürlich! Zeige mir etwas Neues."
                    )

                    break

                if command in [
                    "tipp",
                    "hilfe",
                    "tipp bitte",
                    "hilfe bitte"
                ]:

                    answer = (
                        "Gib mir bitte einen kurzen Hinweis "
                        "zur aktuellen Aufgabe, ohne die "
                        "Lösung direkt zu verraten."
                    )

                history.append({
                    "role": "user",
                    "content": answer
                })
