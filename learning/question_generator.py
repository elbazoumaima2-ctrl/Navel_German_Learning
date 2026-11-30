
import json
from ai.ai_engine import AIEngine


class QuestionGenerator:

    def __init__(self):

        self.ai = AIEngine()

        self.level_guidelines = {
            "A1": (
                "Präsens, einfache Artikel, Personalpronomen, "
                "einfache Hauptsätze."
            ),
            "A2": (
                "Perfekt, Modalverben, Akkusativ, Dativ, "
                "trennbare Verben."
            ),
            "B1": (
                "Nebensätze, Relativsätze, Präpositionen, "
                "Präteritum und einfache Passivformen."
            ),
            "B2": (
                "Konjunktiv II, komplexe Nebensätze, "
                "Passiv und Nominalisierung."
            ),
            "C1": (
                "Konjunktiv I, indirekte Rede, "
                "Partizipialattribute, komplexe Satzstrukturen "
                "und anspruchsvolle Nominalisierungen."
            )
        }

    def generate(self, level, topic="Grammatik"):

        if level not in self.level_guidelines:
            raise ValueError("Ungültiges Sprachniveau")

        guidelines = self.level_guidelines[level]

        prompt = f"""
Du bist eine erfahrene DaF-Lehrkraft.

Erstelle eine mündliche Deutschübung.

Sprachniveau: {level}
Thema: {topic}
Grammatische Orientierung: {guidelines}
Zielgruppe: internationale Studierende.

Regeln:

1. Die Frage muss zum Sprachniveau passen.
2. Die Musterlösung muss grammatikalisch korrekt sein.
3. Der Hinweis darf keine falsche Grammatikregel enthalten.
4. Die Frage muss mündlich beantwortbar sein.
5. Verrate die Lösung nicht in der Frage.
6. Vermeide mehrdeutige Aufgaben.
7. Überprüfe Frage, Lösung und Hinweis vor der Ausgabe.

Antworte ausschließlich mit gültigem JSON:

{{
    "question": "Die Frage",
    "answer": "Die richtige Antwort",
    "hint": "Ein grammatikalisch korrekter Hinweis"
}}

Kein Markdown und keine Emojis.
"""

        response = self.ai.ask(prompt)

        response = response.strip()
        response = response.removeprefix("```json")
        response = response.removeprefix("```")
        response = response.removesuffix("```")

        data = json.loads(response.strip())

        for key in ["question", "answer", "hint"]:

            if not isinstance(data.get(key), str):
                raise ValueError(f"Ungültiges Feld: {key}")

            if not data[key].strip():
                raise ValueError(f"Leeres Feld: {key}")

        return data


if __name__ == "__main__":

    generator = QuestionGenerator()

    for level in ["A1", "B1", "C1"]:

        exercise = generator.generate(level)

        print("\nNiveau:", level)
        print("Frage:", exercise["question"])
        print("Antwort:", exercise["answer"])
        print("Hinweis:", exercise["hint"])
