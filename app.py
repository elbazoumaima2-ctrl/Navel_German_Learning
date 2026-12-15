
from learning.session import StudentSession


def normalize_text(text):

    return text.strip().lower().strip(" .!?")


def normalize_level(text):

    level = normalize_text(text)

    level = level.replace(" ", "")
    level = level.replace("-", "")
    level = level.replace("eins", "1")
    level = level.replace("zwei", "2")

    return level.upper()


def identify_student(navel, session, stop_event, physical=False):

    while not stop_event.is_set():

        navel.speak("Bist du bereits registriert?")

        answer = normalize_text(
            navel.get_input("Registriert? (Ja/Nein): ")
        )

        if answer in ["ja", "j", "yes"]:

            navel.speak(
                "Bitte gib deine Lern-ID über die Tastatur ein."
            )

            student_id = input("Lern-ID: ").strip()

            student = session.login(student_id)

            if student:

                navel.speak(
                    f"Willkommen zurück, {student['name']}! "
                    f"Dein Deutschniveau ist {student['level']}.",
                    emotion="happy"
                )

                return True

            navel.speak(
                "Deine Lern-ID wurde nicht gefunden."
            )

        elif answer in ["nein", "n", "no"]:

            navel.speak("Wie heißt du?")

            name = navel.get_input("Dein Name: ")

            if not name:
                continue

            navel.speak(
                "Was ist dein Deutschniveau? "
                "A eins, A zwei, B eins, B zwei oder C eins?"
            )

            print("A1 | A2 | B1 | B2 | C1")

            while not stop_event.is_set():

                level = normalize_level(
                    navel.get_input("Niveau: ")
                )

                if level in [
                    "A1", "A2", "B1", "B2", "C1"
                ]:
                    break

                if level in [
                    "STOPP", "STOP", "BEENDEN"
                ]:
                    return False

                navel.speak(
                    "Bitte wähle ein gültiges Niveau."
                )

            if stop_event.is_set():
                return False

            student = session.register(name, level)

            print("\nRegistrierung erfolgreich!")
            print("Name:", student["name"])
            print("Niveau:", student["level"])
            print("Lern-ID:", student["student_id"])

            navel.speak(
                f"Willkommen, {name}! "
                "Deine Lern-ID steht auf dem Bildschirm. "
                "Bitte speichere sie.",
                emotion="happy"
            )

            return True

        elif answer in [
            "stopp", "stop", "exit", "beenden"
        ]:

            return False

        else:

            navel.speak(
                "Bitte antworte mit Ja oder Nein."
            )

    return False


def select_input_mode(navel):

    print("\n" + "=" * 45)
    print("INTERAKTIONSMODUS")
    print("=" * 45)

    print("1. Sprachmodus")
    print("2. Tastaturmodus")

    navel.speak(
        "Möchtest du mit mir sprechen "
        "oder die Tastatur benutzen? "
        "Sage eins für Sprachmodus "
        "oder zwei für Tastaturmodus."
    )

    while True:

        choice = normalize_text(
            navel.get_input("Deine Auswahl: ")
        )

        if choice in [
            "1", "eins", "sprachmodus",
            "sprache", "sprechen", "stimme"
        ]:

            navel.set_input_mode("voice")

            navel.speak(
                "Der Sprachmodus ist aktiviert.",
                emotion="happy"
            )

            return True

        elif choice in [
            "2", "zwei", "tastaturmodus",
            "tastatur", "schreiben"
        ]:

            navel.set_input_mode("keyboard")

            navel.speak(
                "Der Tastaturmodus ist aktiviert."
            )

            return True

        elif choice in [
            "stopp", "stop", "beenden", "exit"
        ]:

            return False

        else:

            navel.speak(
                "Bitte wähle eins oder zwei."
            )


def robot_loop(navel, stop_event, physical=False):

    from games.escape_room import EscapeRoom
    from games.learning_game import LearningGame
    from games.daily_mission import DailyMission
    from games.vision_game import VisionGame
    from games.conversation import Conversation
    from games.detective import DetectiveGame
    from games.robot_quest import RobotQuest

    session = StudentSession()

    # Voice is the default mode on both platforms.

    navel.set_input_mode("voice")

    navel.speak(
        "Hallo! Ich bin Navel, "
        "dein persönlicher Deutschlernroboter.",
        emotion="happy"
    )

    if not select_input_mode(navel):

        stop_event.set()
        return

    while not stop_event.is_set():

        if not session.is_logged_in():

            if not identify_student(
                navel, session, stop_event, physical
            ):
                break

        print("\n" + "=" * 45)
        print("NAVEL - DEUTSCH LERNEN")
        print("=" * 45)

        print("Name:", session.get_name())
        print("Niveau:", session.get_level())
        print("Lern-ID:", session.get_student_id())

        mode = (
            "Sprache"
            if navel.get_input_mode() == "voice"
            else "Tastatur"
        )

        print("Eingabemodus:", mode)

        print("-" * 45)

        print("1. Escape Room")
        print("2. Personalisiertes Deutschtraining")
        print("3. Mission Alltag")
        print("4. Kameraspiel")
        print("5. Freies Gespräch")
        print("6. Detektivspiel")
        print("7. Roboter-Mission")
        print("8. Abmelden")
        print("9. Beenden")
        print("10. Eingabemodus wechseln")

        navel.speak(
            f"{session.get_name()}, "
            "was möchtest du heute lernen?"
        )

        if navel.get_input_mode() == "voice":

            navel.speak(
                "Eins für Escape Room, "
                "zwei für Deutschtraining, "
                "drei für Mission Alltag, "
                "vier für das Kameraspiel, "
                "fünf für ein freies Gespräch, "
                "sechs für das Detektivspiel, "
                "sieben für die Roboter-Mission, "
                "acht zum Abmelden, "
                "neun zum Beenden, "
                "oder zehn, um den Eingabemodus "
                "zu wechseln."
            )

        choice = normalize_text(
            navel.get_input("Deine Auswahl: ")
        )

        commands = {

            "eins": "1",
            "zwei": "2",
            "drei": "3",
            "vier": "4",
            "fünf": "5",
            "sechs": "6",
            "sieben": "7",
            "acht": "8",
            "neun": "9",
            "zehn": "10",

            "escape room": "1",
            "deutschtraining": "2",
            "personalisiertes deutschtraining": "2",
            "mission alltag": "3",
            "kameraspiel": "4",
            "freies gespräch": "5",
            "detektivspiel": "6",
            "detektiv": "6",
            "roboter-mission": "7",
            "robotermission": "7",
            "roboter mission": "7",

            "abmelden": "8",
            "logout": "8",

            "beenden": "9",
            "stopp": "9",
            "stop": "9",
            "exit": "9",
            "auf wiedersehen": "9",

            "eingabemodus wechseln": "10",
            "modus wechseln": "10",
            "sprachmodus": "voice",
            "tastaturmodus": "keyboard"
        }

        choice = commands.get(choice, choice)

        if stop_event.is_set():
            break

        try:

            if choice == "1":

                EscapeRoom(
                    navel, session, physical
                ).play()

            elif choice == "2":

                LearningGame(
                    navel, session, physical
                ).play()

            elif choice == "3":

                DailyMission(
                    navel, session, physical
                ).play()

            elif choice == "4":

                VisionGame(
                    navel, session, physical
                ).play()

            elif choice == "5":

                Conversation(
                    navel, session, physical
                ).play()

            elif choice == "6":

                DetectiveGame(
                    navel, session, physical
                ).play()

            elif choice == "7":

                RobotQuest(
                    navel, session, physical
                ).play()

            elif choice == "8":

                navel.speak(
                    f"Bis bald, {session.get_name()}!",
                    emotion="happy"
                )

                session.logout()

            elif choice == "9":

                navel.speak(
                    f"Auf Wiedersehen, "
                    f"{session.get_name()}!",
                    emotion="happy"
                )

                session.logout()

                stop_event.set()

                break

            elif choice == "10":

                if not select_input_mode(navel):
                    break

            elif choice == "voice":

                navel.set_input_mode("voice")

                navel.speak(
                    "Der Sprachmodus ist aktiviert."
                )

            elif choice == "keyboard":

                navel.set_input_mode("keyboard")

                navel.speak(
                    "Der Tastaturmodus ist aktiviert."
                )

            else:

                navel.speak(
                    "Bitte wähle eine Zahl "
                    "zwischen eins und zehn "
                    "oder nenne den Namen eines Spiels."
                )

        except Exception as error:

            print("Fehler:", error)

            navel.speak(
                "Ein Fehler ist aufgetreten."
            )

    stop_event.set()
