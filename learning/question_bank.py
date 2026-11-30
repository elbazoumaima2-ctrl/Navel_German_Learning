
import random


class QuestionBank:

    def __init__(self):

        self.questions = {

            "A1": [
                {
                    "topic": "Verben",
                    "question": "Ergänze: Ich ... müde.",
                    "answers": ["bin", "ich bin müde"],
                    "hint": "Konjugiere das Verb sein."
                },
                {
                    "topic": "Wortschatz",
                    "question": "Welches Tier bellt?",
                    "answers": ["hund", "der hund", "ein hund"],
                    "hint": "Dieses Tier ist ein Haustier."
                }
            ],

            "A2": [
                {
                    "topic": "Dativ",
                    "question": (
                        "Ergänze den bestimmten Artikel: "
                        "Ich danke ... Lehrerin."
                    ),
                    "answers": ["der", "der lehrerin"],
                    "hint": "Das Verb danken verlangt den Dativ."
                },
                {
                    "topic": "Perfekt",
                    "question": "Bilde das Perfekt: Ich kaufe Brot.",
                    "answers": ["ich habe brot gekauft"],
                    "hint": "Benutze haben und das Partizip II."
                }
            ],

            "B1": [
                {
                    "topic": "Nebensätze",
                    "question": (
                        "Verbinde die Sätze mit weil: "
                        "Ich bleibe zu Hause. Ich bin krank."
                    ),
                    "answers": [
                        "ich bleibe zu hause weil ich krank bin",
                        "weil ich krank bin bleibe ich zu hause"
                    ],
                    "hint": "Das Verb steht am Ende des Nebensatzes."
                },
                {
                    "topic": "Relativsätze",
                    "question": (
                        "Ergänze das Relativpronomen: "
                        "Der Mann, ... dort steht, ist mein Vater."
                    ),
                    "answers": ["der"],
                    "hint": "Das Relativpronomen steht im Nominativ."
                }
            ],

            "B2": [
                {
                    "topic": "Passiv",
                    "question": (
                        "Formuliere im Passiv: "
                        "Die Studenten schreiben den Bericht."
                    ),
                    "answers": [
                        "der bericht wird von den studenten geschrieben",
                        "der bericht wird geschrieben"
                    ],
                    "hint": "Benutze werden und das Partizip II."
                },
                {
                    "topic": "Konjunktiv II",
                    "question": (
                        "Formuliere im Konjunktiv II: "
                        "Wenn ich Zeit habe, komme ich."
                    ),
                    "answers": [
                        "wenn ich zeit hätte würde ich kommen",
                        "wenn ich zeit hätte käme ich"
                    ],
                    "hint": "Verwende hätte und würde oder käme."
                }
            ],

            "C1": [
                {
                    "topic": "Indirekte Rede",
                    "question": (
                        "Formuliere in indirekter Rede "
                        "mit Konjunktiv I: "
                        "Er sagt: Ich bin krank."
                    ),
                    "answers": [
                        "er sagt er sei krank",
                        "er sagt dass er krank sei"
                    ],
                    "hint": "Benutze den Konjunktiv I von sein."
                },
                {
                    "topic": "Partizipialattribute",
                    "question": (
                        "Forme den Relativsatz in ein "
                        "Partizipialattribut um: "
                        "Der Student, der die Aufgabe bearbeitet."
                    ),
                    "answers": [
                        "der die aufgabe bearbeitende student"
                    ],
                    "hint": "Verwende das Partizip I."
                }
            ]
        }

    def get_question(self, level, topic=None):

        if level not in self.questions:
            raise ValueError("Ungültiges Sprachniveau")

        available = self.questions[level]

        if topic:
            available = [
                question for question in available
                if question["topic"] == topic
            ]

        if not available:
            raise ValueError("Keine passende Frage gefunden")

        exercise = random.choice(available).copy()
        exercise["level"] = level

        return exercise


# Test the question bank

if __name__ == "__main__":

    bank = QuestionBank()

    for level in ["A1", "A2", "B1", "B2", "C1"]:

        exercise = bank.get_question(level)

        print("\nNiveau:", level)
        print("Thema:", exercise["topic"])
        print("Frage:", exercise["question"])
        print("Antworten:", exercise["answers"])
        print("Hinweis:", exercise["hint"])

    print("\nQuestion bank test completed!")
