import random
from collections import deque

from ai.ai_engine import AIEngine
from ai.intent_recognition import IntentRecognition


class RobotQuest:

    def __init__(self, navel, session, physical=False):

        self.navel = navel
        self.session = session
        self.physical = physical
        self.ai = AIEngine()

        self.size = 5
        self.position = (4, 0)
        self.goal = (0, 4)
        self.obstacles = set()
        self.moves = 0

        self.directions = {
            "LINKS": (0, -1),
            "RECHTS": (0, 1),
            "OBEN": (-1, 0),
            "UNTEN": (1, 0)
        }

    def set_emotion(self, emotion):

        self.navel.set_emotion(emotion)

    def listen(self):

        return self.navel.get_input(
            "Dein Befehl (Richtung / Tipp / Position / Ziel / Stopp): "
        )

    def recognize_intent(self, answer):

        intent = IntentRecognition.recognize(
            answer,
            allowed=["stop", "hint", "repeat"]
        )

        if intent != "answer":

            return intent

        normalized = IntentRecognition.normalize(answer)

        position_commands = [
            "position",
            "wo bist du",
            "wo sind wir",
            "wo befindest du dich",
            "kannst du mir sagen wo du bist",
            "sag mir deine position",
            "was ist deine aktuelle position"
        ]

        goal_commands = [
            "ziel",
            "wo ist das ziel",
            "wo befindet sich das ziel",
            "kannst du mir sagen wo das ziel ist",
            "zeig mir das ziel",
            "wo müssen wir hin"
        ]

        stop_commands = [
            "zurück",
            "ich möchte die mission beenden",
            "lass uns die mission beenden"
        ]

        if normalized in position_commands:

            return "position"

        if normalized in goal_commands:

            return "goal"

        if normalized in stop_commands:

            return "stop"

        return "answer"

    def generate_map(self):

        self.position = (4, 0)
        self.goal = (0, 4)
        self.moves = 0

        cells = [
            (row, col)
            for row in range(self.size)
            for col in range(self.size)
            if (row, col) not in [
                self.position,
                self.goal
            ]
        ]

        while True:

            self.obstacles = set(
                random.sample(cells, 4)
            )

            if self.find_path() is not None:

                break

    def show_map(self):

        print("\n" + "=" * 25)
        print("ROBOTER-MISSION")
        print("=" * 25)

        for row in range(self.size):

            line = []

            for col in range(self.size):

                cell = (row, col)

                if cell == self.position:

                    line.append("R")

                elif cell == self.goal:

                    line.append("Z")

                elif cell in self.obstacles:

                    line.append("X")

                else:

                    line.append(".")

            print(" ".join(line))

        print("\nR = Roboter")
        print("Z = Ziel")
        print("X = Hindernis")
        print("Schritte:", self.moves)
        print("=" * 25)

    def valid_position(self, position):

        row, col = position

        return (
            0 <= row < self.size
            and 0 <= col < self.size
            and position not in self.obstacles
        )

    def find_path(self):

        queue = deque([
            (self.position, [])
        ])

        visited = {self.position}

        while queue:

            position, path = queue.popleft()

            if position == self.goal:

                return path

            for direction, movement in self.directions.items():

                next_position = (
                    position[0] + movement[0],
                    position[1] + movement[1]
                )

                if (
                    self.valid_position(next_position)
                    and next_position not in visited
                ):

                    visited.add(next_position)

                    queue.append((
                        next_position,
                        path + [direction]
                    ))

        return None

    def describe_position(self):

        row, col = self.position

        available = []

        for direction, movement in self.directions.items():

            next_position = (
                row + movement[0],
                col + movement[1]
            )

            if self.valid_position(next_position):

                available.append(
                    direction.lower()
                )

        message = (
            f"Ich bin in Zeile {row + 1}, "
            f"Spalte {col + 1}. "
        )

        if available:

            message += (
                "Ich kann nach "
                + " oder ".join(available)
                + " gehen."
            )

        self.navel.speak(message)

    def describe_goal(self):

        row, col = self.goal

        self.navel.speak(
            f"Das Ziel ist in Zeile {row + 1}, "
            f"Spalte {col + 1}."
        )

    def interpret_command(self, answer):

        command = IntentRecognition.normalize(answer)

        direct_commands = {}

        for direction in self.directions:

            word = direction.lower()

            expressions = [
                word,
                f"nach {word}",
                f"geh nach {word}",
                f"gehe nach {word}",
                f"geh einen schritt nach {word}",
                f"gehe einen schritt nach {word}",
                f"bewege dich nach {word}",
                f"kannst du nach {word} gehen",
                f"kannst du dich nach {word} bewegen",
                f"ich möchte dass du nach {word} gehst"
            ]

            for expression in expressions:

                direct_commands[expression] = direction

        if command in direct_commands:

            return direct_commands[command]

        # Reject explicit negation and multiple directions
        # before asking the LLM.

        words = set(command.split())

        if words.intersection({
            "nicht", "kein", "keine", "keinen", "niemals"
        }):

            return "UNGUELTIG"

        mentioned_directions = [
            direction
            for direction in self.directions
            if direction.lower() in words
        ]

        if len(mentioned_directions) > 1:

            return "UNGUELTIG"

        level = self.session.get_level()

        prompt = f"""
        Du interpretierst deutsche Roboterbefehle
        für ein virtuelles Labyrinth.

        Deutschniveau: {level}

        Der Student sagt:
        {answer}

        Erkenne genau eine Bewegungsrichtung.

        Erlaubte Antworten:

        LINKS
        RECHTS
        OBEN
        UNTEN
        UNGUELTIG

        Akzeptiere höfliche Formulierungen
        und einfache Imperative.

        Berücksichtige mögliche Fehler
        der automatischen Spracherkennung.

        Der Roboter darf sich nur einen Schritt
        in genau eine Richtung bewegen.

        Antworte UNGUELTIG, wenn:

        - Mehrere Richtungen genannt werden.
        - Mehrere Schritte verlangt werden.
        - Die Anweisung unklar ist.
        - Eine Bewegung verneint wird.
        - Keine Bewegung verlangt wird.

        Antworte ausschließlich mit einem
        der erlaubten Wörter.
        """

        response = self.ai.ask(prompt)

        direction = response.strip().upper()

        if direction in self.directions:

            return direction

        return "UNGUELTIG"

    def move(self, direction):

        movement = self.directions[direction]

        new_position = (
            self.position[0] + movement[0],
            self.position[1] + movement[1]
        )

        if not self.valid_position(new_position):

            self.navel.speak(
                "Oh nein! Dort ist ein Hindernis "
                "oder das Ende des Spielfelds. "
                "Versuche eine andere Richtung.",
                emotion="sad"
            )

            return False

        self.position = new_position
        self.moves += 1

        self.navel.speak(
            f"Ich gehe nach {direction.lower()}.",
            emotion="happy"
        )

        return True

    def give_hint(self):

        path = self.find_path()

        if path:

            self.navel.speak(
                "Mein Tipp: Sage "
                f"Geh nach {path[0].lower()}."
            )

        elif self.position == self.goal:

            self.navel.speak(
                "Wir haben das Ziel bereits erreicht!"
            )

        else:

            self.navel.speak(
                "Ich konnte keinen Weg zum Ziel finden."
            )

    def play(self):

        if not self.session.is_logged_in():

            self.navel.speak(
                "Bitte melde dich zuerst an."
            )

            return

        name = self.session.get_name()
        level = self.session.get_level()

        self.generate_map()

        print("Spieler:", name)
        print("Sprachniveau:", level)
        print("Eingabemodus:", self.navel.get_input_mode())

        self.navel.speak(
            f"Hallo {name}! "
            "Willkommen zur Roboter-Mission!",
            emotion="happy"
        )

        self.navel.speak(
            "Deine Aufgabe ist es, mich sicher "
            "durch ein virtuelles Labyrinth "
            "zum Ziel zu führen."
        )

        self.describe_goal()

        self.navel.speak(
            "Benutze deutsche Befehle "
            "und vermeide Hindernisse."
        )

        if level in ["A1", "A2"]:

            self.navel.speak(
                "Du kannst zum Beispiel sagen: "
                "Geh nach links oder geh nach oben."
            )

        self.navel.speak(
            "Du kannst mich jederzeit um einen Tipp bitten. "
            "Du kannst mich fragen, wo ich bin "
            "oder wo sich das Ziel befindet. "
            "Du kannst die Mission jederzeit beenden."
        )

        empty_attempts = 0

        try:

            while True:

                self.show_map()

                if self.position == self.goal:

                    self.navel.speak(
                        f"Fantastisch, {name}! "
                        "Wir haben unser Ziel erreicht. "
                        f"Du hast {self.moves} Schritte gebraucht.",
                        emotion="happy"
                    )

                    return

                self.describe_position()

                self.navel.speak(
                    "Wohin soll ich gehen?"
                )

                while True:

                    self.set_emotion("listening")

                    answer = (self.listen() or "").strip()

                    intent = self.recognize_intent(answer)

                    print("Erkannte Absicht:", intent)

                    if not answer or intent == "empty":

                        empty_attempts += 1

                        if empty_attempts >= 3:

                            self.navel.speak(
                                "Versuche es noch einmal. "
                                "Du kannst Tastaturmodus oder Stopp sagen."
                            )

                            empty_attempts = 0

                        else:

                            self.navel.speak("Bitte noch einmal.")

                        continue

                    empty_attempts = 0

                    command = IntentRecognition.normalize(answer)

                    if command in ["tastatur", "tastaturmodus"]:

                        self.navel.set_input_mode("keyboard")
                        self.navel.speak("Der Tastaturmodus ist aktiviert.")
                        continue

                    if command == "sprachmodus":

                        self.navel.set_input_mode("voice")
                        self.navel.speak("Der Sprachmodus ist aktiviert.")
                        continue

                    if intent == "stop":

                        self.navel.speak(
                            "Die Mission wurde beendet. "
                            "Vielen Dank fürs Mitspielen!",
                            emotion="happy"
                        )

                        return

                    if intent == "hint":

                        self.give_hint()

                        continue

                    if intent == "position":

                        self.describe_position()

                        continue

                    if intent == "goal":

                        self.describe_goal()

                        continue

                    if intent == "repeat":

                        self.describe_position()

                        self.navel.speak(
                            "Wohin soll ich gehen?"
                        )

                        continue

                    try:

                        self.set_emotion("thinking")

                        direction = self.interpret_command(
                            answer
                        )

                        if direction == "UNGUELTIG":

                            self.navel.speak(
                                "Ich habe deinen Befehl "
                                "nicht verstanden. "
                                "Bitte nenne genau eine Richtung."
                            )

                            continue

                        if self.move(direction):

                            break

                    except Exception as error:

                        print("Robot Quest Fehler:", error)

                        self.navel.speak(
                            "Ein technischer Fehler "
                            "ist aufgetreten. "
                            "Bitte versuche es erneut."
                        )

        finally:

            self.set_emotion("neutral")