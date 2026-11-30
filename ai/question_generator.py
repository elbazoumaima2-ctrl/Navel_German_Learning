
import json

from ai.ai_engine import AIEngine


class AIQuestionGenerator:

    def __init__(self):

        self.ai = AIEngine()

    def generate(self, level="B1",
                 game="grammar",
                 topic="Alltag",
                 previous_questions=None):

        if previous_questions is None:
            previous_questions = []

        if level not in ["A1", "A2", "B1", "B2", "C1"]:
            raise ValueError("Ungültiges Sprachniveau.")

        game_types = {
            "grammar": "Eine deutsche Grammatikübung",
            "escape_room": "Ein sprachliches Rätsel",
            "daily_mission": "Eine realistische Alltagssituation"
        }

        if game not in game_types:
            raise ValueError("Ungültiger Spieltyp.")

        prompt = f"""
        Du bist ein erfahrener Deutschlehrer.

        Erstelle eine neue Deutschübung.

        Sprachniveau: {level}
        Übungstyp: {game_types[game]}
        Thema: {topic}

        Regeln:
        - Verwende das passende Sprachniveau.
        - Stelle eine klare und verständliche Frage.
        - Verwende korrekte deutsche Grammatik.
        - Gib eine mögliche richtige Antwort.
        - Gib einen kurzen hilfreichen Hinweis.
        - Wiederhole keine dieser Fragen:
          {json.dumps(previous_questions[-10:], ensure_ascii=False)}

        Antworte ausschließlich als JSON:

        {{
            "level": "{level}",
            "topic": "{topic}",
            "question": "Die neue Frage",
            "answers": ["Eine richtige Antwort"],
            "hint": "Ein kurzer Hinweis"
        }}
        """

        try:

            response = self.ai.ask(prompt)

            response = response.strip()

            if response.startswith("```"):
                response = response.split("\n", 1)[1]
                response = response.rsplit("```", 1)[0]

            question = json.loads(response)

            required_keys = [
                "level",
                "topic",
                "question",
                "answers",
                "hint"
            ]

            if not isinstance(question, dict):
                raise ValueError("Ungültiges JSON-Format.")

            for key in required_keys:

                if key not in question:
                    raise ValueError(f"Fehlendes Feld: {key}")

            for key in ["level", "topic", "question", "hint"]:

                if not isinstance(question[key], str):
                    raise ValueError(f"Ungültiges Feld: {key}")

                if not question[key].strip():
                    raise ValueError(f"Leeres Feld: {key}")

            if question["level"] != level:
                raise ValueError("Falsches Sprachniveau.")

            if not isinstance(question["answers"], list):
                raise ValueError("Ungültige Antworten.")

            if not question["answers"]:
                raise ValueError("Keine Antwort vorhanden.")

            if not all(
                isinstance(a, str) and a.strip()
                for a in question["answers"]
            ):
                raise ValueError("Ungültige Antwort.")

            if question["question"].strip().lower() in [
                q.strip().lower() for q in previous_questions
            ]:
                raise ValueError("Wiederholte Frage.")

            return question

        except Exception as error:

            print("Fehler bei der Fragengenerierung:", error)

            return None
