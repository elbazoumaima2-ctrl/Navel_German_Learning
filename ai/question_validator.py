
import json

from ai.ai_engine import AIEngine
from ai.german_rules import GermanRules


class AIQuestionValidator:

    def __init__(self):

        self.ai = AIEngine()
        self.rules = GermanRules()

    def validate(self, question):

        if not isinstance(question, dict):
            return False

        required_keys = [
            "level",
            "topic",
            "question",
            "answers",
            "hint"
        ]

        for key in required_keys:

            if key not in question:
                return False

        for key in ["level", "topic", "question", "hint"]:

            if not isinstance(question[key], str):
                return False

            if not question[key].strip():
                return False

        if question["level"] not in [
            "A1", "A2", "B1", "B2", "C1"
        ]:
            return False

        if not isinstance(question["answers"], list):
            return False

        if not question["answers"]:
            return False

        if not all(
            isinstance(a, str) and a.strip()
            for a in question["answers"]
        ):
            return False

        # Layer 1: Deterministic validation

        rule_result = self.rules.check_article(question)

        if rule_result is False:

            print("Frage durch Grammatikregeln abgelehnt.")

            return False

        if rule_result is True:

            print("Artikel durch Grammatikregeln bestätigt.")

        # Layer 2: AI validation

        prompt = f"""
        Du bist ein erfahrener Deutschlehrer.

        Überprüfe diese Deutschübung unabhängig:

        {json.dumps(question, ensure_ascii=False)}

        Vertraue nicht automatisch der angegebenen Antwort.

        Löse die Aufgabe zuerst selbst.

        Prüfe:

        1. Grammatik
        2. Verständlichkeit
        3. Richtigkeit der Antworten
        4. Passendes Sprachniveau
        5. Richtigkeit des Hinweises

        Wenn ein Fehler vorhanden ist,
        setze valid auf false.

        Antworte ausschließlich als JSON:

        {{
            "valid": true,
            "reason": "Kurze Begründung"
        }}
        """

        try:

            response = self.ai.ask(prompt).strip()

            if response.startswith("```"):

                response = response.split("\n", 1)[1]
                response = response.rsplit("```", 1)[0]

            result = json.loads(response)

            if not isinstance(result, dict):
                return False

            if type(result.get("valid")) is not bool:
                return False

            print(
                "KI-Validierung:",
                result.get("reason", "")
            )

            return result["valid"]

        except Exception as error:

            print("Validierungsfehler:", error)

            return False
