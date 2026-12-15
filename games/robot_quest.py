
import random
from collections import deque

from ai.ai_engine import AIEngine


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

    def listen(self):

        return self.navel.get_input(
            "Dein Befehl (Tipp / Stopp): "
        )

    def generate_map(self):

        self.position = (4, 0)
        self.goal = (0, 4)
        self.moves = 0

        cells = [
            (row, col)
            for row in range(self.size)
            for col in range(self.size)
            if (row, col) not in [
                self.position, self.goal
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

                available.append(direction.lower())

        self.navel.speak(
            f"Ich bin in Zeile {row + 1}, "
            f"Spalte {col + 1}. "
            "Ich kann nach "
            + " oder ".join(available)
            + " gehen."
        )

    def interpret_command(self, answer):

        command = answer.lower().strip(" .!?")

        direct_commands = {
            "links": "LINKS",
            "nach links": "LINKS",
            "geh nach links": "LINKS",
            "gehe nach links": "LINKS",

            "rechts": "RECHTS",
            "nach rechts": "RECHTS",
            "geh nach rechts": "RECHTS",
            "gehe nach rechts": "RECHTS",

            "oben": "OBEN",
            "nach oben": "OBEN",
            "geh nach oben": "OBEN",
            "gehe nach oben": "OBEN",

            "unten": "UNTEN",
            "nach unten": "UNTEN",
            "geh nach unten": "UNTEN",
            "gehe nach unten": "UNTEN"
        }

        if command in direct_commands:

            return direct_commands[command]

        level = self.session.get_level()

        prompt = f"""
Du interpretierst deutsche Roboterbefehle.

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

Der Student kann mündlich antworten.
Berücksichtige mögliche Fehler der
automatischen Spracherkennung.

Akzeptiere unterschiedliche höfliche
Formulierungen und einfache Imperative.

Wenn mehrere Richtungen genannt werden,
mehrere Schritte verlangt werden,
die Anweisung unklar ist,
eine Bewegung verneint wird oder
keine Bewegung verlangt wird,
antworte UNGUELTIG.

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
            "zum Ziel zu führen."
        )

        self.navel.speak(
            "Das Ziel ist in Zeile eins, Spalte fünf. "
            "Benutze deutsche Befehle. "
            "Vermeide Hindernisse."
        )

        if level in ["A1", "A2"]:

            self.navel.speak(
                "Du kannst zum Beispiel sagen: "
                "Geh nach links oder geh nach oben."
            )

        self.navel.speak(
            "Sage Tipp, wenn du Hilfe brauchst. "
            "Sage Position, wenn du wissen möchtest, "
            "wo ich bin. "
            "Sage Stopp, um das Spiel zu beenden."
        )

        while True:

            self.show_map()

            if self.position == self.goal:

                self.navel.speak(
                    f"Fantastisch, {name}! "
                    "Wir haben unser Ziel erreicht. "
                    f"Du hast {self.moves} Schritte gebraucht.",
                    emotion="happy"
                )

                break

            self.describe_position()

            self.navel.speak(
                "Wohin soll ich gehen?"
            )

            self.navel.set_emotion("listening")

            answer = self.listen()

            if not answer:

                self.navel.speak(
                    "Bitte wiederhole deinen Befehl."
                )

                continue

            command = answer.lower().strip(" .!?")

            if command in [
                "stopp",
                "stop",
                "exit",
                "beenden",
                "zurück"
            ]:

                self.navel.speak(
                    "Die Mission wurde beendet."
                )

                break

            if command in [
                "tipp",
                "hilfe",
                "tipp bitte",
                "hilfe bitte",
                "einen tipp"
            ]:

                self.give_hint()

                continue

            if command in [
                "position",
                "wo bist du",
                "wo sind wir",
                "wiederholen"
            ]:

                # The next iteration describes
                # the current position again.

                continue

            if command in [
                "ziel",
                "wo ist das ziel"
            ]:

                self.navel.speak(
                    "Das Ziel ist in Zeile eins, "
                    "Spalte fünf."
                )

                continue

            try:

                self.navel.set_emotion("thinking")

                direction = self.interpret_command(answer)

                if direction == "UNGUELTIG":

                    self.navel.speak(
                        "Ich habe deinen Befehl "
                        "nicht verstanden. "
                        "Bitte nenne eine Richtung."
                    )

                    continue

                self.move(direction)

            except Exception as error:

                print("Robot Quest Fehler:", error)

                self.navel.speak(
                    "Ein technischer Fehler ist aufgetreten. "
                    "Bitte versuche es erneut."
                )

        self.navel.set_emotion("neutral")
