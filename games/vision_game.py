import cv2

from ai.ai_engine import AIEngine
from ai.intent_recognition import IntentRecognition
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
            "Student (Antwort / Neu / Tipp / Wiederholen / Stopp): "
        )

    def recognize_intent(self, answer):

        intent = IntentRecognition.recognize(
            answer,
            allowed=["stop", "hint", "repeat"]
        )

        if intent != "answer":

            return intent

        normalized = IntentRecognition.normalize(answer)

        new_commands = [
            "neu",
            "neuer gegenstand",
            "neues objekt",
            "anderer gegenstand",
            "ich möchte einen neuen gegenstand zeigen",
            "ich möchte dir etwas anderes zeigen",
            "lass uns ein neues objekt suchen",
            "ich möchte etwas anderes zeigen"
        ]

        if normalized in new_commands:

            return "new"

        return "answer"

    def wait_until_ready(self):

        empty_attempts = 0

        while True:

            answer = self.listen()

            intent = self.recognize_intent(answer)

            if intent == "stop":

                return False

            if intent == "empty":

                empty_attempts += 1

                if empty_attempts >= 3:

                    return False

                self.navel.speak(
                    "Ich habe dich nicht verstanden."
                )

                continue

            empty_attempts = 0

            normalized = IntentRecognition.normalize(answer)

            ready_commands = [
                "bereit",
                "ja",
                "fertig",
                "ich bin bereit",
                "ja ich bin bereit",
                "du kannst anfangen",
                "du kannst schauen",
                "ich bin fertig",
                "los"
            ]

            if normalized in ready_commands:

                return True

            self.navel.speak(
                "Sag mir, wenn du bereit bist."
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
                        "Sag mir, wenn du bereit bist."
                    )

                    if not self.wait_until_ready():

                        return []

                    self.set_emotion("thinking")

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

                        return objects.copy()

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
                "Sag mir, wenn du bereit bist."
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
            "Zeige mir einen Gegenstand. "
            "Wir machen gemeinsam Deutschübungen. "
            "Du kannst mich um einen Tipp bitten, "
            "eine Frage wiederholen lassen, "
            "mir einen neuen Gegenstand zeigen "
            "oder das Spiel beenden."
        )

        try:

            while True:

                objects = self.scan_objects()

                if not objects:

                    self.navel.speak(
                        "Das Kameraspiel wurde beendet."
                    )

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
                        Vermeide wiederholte Aufgaben.

                        Verwende nur erkannte Gegenstände
                        als Grundlage der Übungen.

                        Passe die Übungen an das Niveau an.
                        Frage nicht erneut nach dem Niveau.

                        Der Student kann mündlich antworten.

                        Berücksichtige mögliche Fehler der
                        automatischen Spracherkennung.

                        Formuliere Aufgaben so, dass sie
                        mündlich beantwortet werden können.

                        Regeln für Spielbefehle:

                        - Gib bei einem Tipp nur einen Hinweis.
                        - Verrate nicht die richtige Lösung.
                        - Bleibe bei der aktuellen Aufgabe.
                        - Bewerte Spielbefehle nicht als Antworten.
                        - Wiederhole bei Bedarf dieselbe Aufgabe.
                        - Erstelle bei einer Wiederholung
                          keine neue Aufgabe.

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

                        message = self.ai.ask(history)

                        if not message or not message.strip():

                            raise ValueError(
                                "Leere KI-Antwort."
                            )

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

                    empty_attempts = 0

                    while True:

                        self.set_emotion("listening")

                        answer = self.listen()

                        intent = self.recognize_intent(
                            answer
                        )

                        print("Erkannte Absicht:", intent)

                        if intent == "empty":

                            empty_attempts += 1

                            if empty_attempts >= 3:

                                self.navel.speak(
                                    "Ich konnte dich leider "
                                    "nicht verstehen. "
                                    "Wir kehren zum Hauptmenü zurück."
                                )

                                return

                            self.navel.speak(
                                "Kannst du das bitte wiederholen?"
                            )

                            continue

                        break

                    if intent == "stop":

                        self.navel.speak(
                            f"Vielen Dank fürs Mitspielen, {name}!",
                            emotion="happy"
                        )

                        return

                    if intent == "new":

                        self.navel.speak(
                            "Natürlich! Zeige mir etwas Neues."
                        )

                        break

                    if intent == "hint":

                        user_message = (
                            "Gib mir bitte einen kurzen Hinweis "
                            "zur aktuellen Aufgabe, ohne die "
                            "Lösung direkt zu verraten."
                        )

                    elif intent == "repeat":

                        user_message = (
                            "Wiederhole die aktuelle Aufgabe. "
                            "Stelle keine neue Frage."
                        )

                    else:

                        user_message = answer

                    history.append({
                        "role": "user",
                        "content": user_message
                    })

        finally:

            self.set_emotion("neutral")