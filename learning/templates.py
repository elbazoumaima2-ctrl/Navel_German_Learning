
import random


class QuestionTemplates:

    def __init__(self):

        self.nouns = [
            ("Mann", "dem"),
            ("Frau", "der"),
            ("Kind", "dem"),
            ("Lehrer", "dem"),
            ("Lehrerin", "der"),
            ("Studentin", "der"),
            ("Professor", "dem"),
            ("Nachbarin", "der"),
            ("Freund", "dem"),
            ("Kindern", "den")
        ]

        self.subjects = [
            ("Ich", "helfe"),
            ("Du", "hilfst"),
            ("Er", "hilft"),
            ("Sie", "hilft"),
            ("Wir", "helfen"),
            ("Ihr", "helft")
        ]

    # A1 - Verb conjugation

    def generate_a1(self):

        subjects = ["Ich", "Du", "Er", "Wir", "Ihr"]

        verbs = [
            ("lernen", "Deutsch",
             ["lerne", "lernst", "lernt", "lernen", "lernt"]),

            ("spielen", "Fußball",
             ["spiele", "spielst", "spielt", "spielen", "spielt"]),

            ("kaufen", "Brot",
             ["kaufe", "kaufst", "kauft", "kaufen", "kauft"]),

            ("machen", "Sport",
             ["mache", "machst", "macht", "machen", "macht"]),

            ("hören", "Musik",
             ["höre", "hörst", "hört", "hören", "hört"])
        ]

        index = random.randrange(len(subjects))

        subject = subjects[index]

        infinitive, complement, forms = random.choice(verbs)

        answer = forms[index]

        return {
            "level": "A1",
            "topic": "Verben",
            "question": (
                f"Ergänze das Verb {infinitive}: "
                f"{subject} ... {complement}."
            ),
            "answers": [
                answer,
                f"{subject} {answer} {complement}"
            ],
            "hint": (
                f"Achte auf die Verbendung "
                f"für das Subjekt {subject}."
            )
        }

    # A2 - Dativ

    def generate_dativ(self):

        noun, article = random.choice(self.nouns)

        subject, verb = random.choice(self.subjects)

        return {
            "level": "A2",
            "topic": "Dativ",
            "question": (
                "Ergänze den bestimmten Artikel: "
                f"{subject} {verb} ... {noun}."
            ),
            "answers": [
                article,
                f"{article} {noun}".lower(),
                f"{subject} {verb} {article} {noun}".lower()
            ],
            "hint": "Das Verb helfen verlangt den Dativ.",
            "rule": "helfen + Dativ"
        }

    # B1 - Subordinate clauses

    def generate_b1(self):

        sentences = [
            (
                "Ich bleibe zu Hause",
                "Ich bin krank",
                "ich krank bin",
                "bleibe ich zu Hause"
            ),
            (
                "Ich lerne Deutsch",
                "Ich wohne in Deutschland",
                "ich in Deutschland wohne",
                "lerne ich Deutsch"
            ),
            (
                "Er geht ins Bett",
                "Er ist müde",
                "er müde ist",
                "geht er ins Bett"
            ),
            (
                "Wir nehmen den Bus",
                "Es regnet",
                "es regnet",
                "nehmen wir den Bus"
            ),
            (
                "Sie kauft Wasser",
                "Sie hat Durst",
                "sie Durst hat",
                "kauft sie Wasser"
            )
        ]

        main, reason, subordinate, inverted = random.choice(
            sentences
        )

        return {
            "level": "B1",
            "topic": "Nebensätze",
            "question": (
                "Verbinde die Sätze mit weil: "
                f"{main}. {reason}."
            ),
            "answers": [
                f"{main}, weil {subordinate}.",
                f"Weil {subordinate}, {inverted}."
            ],
            "hint": (
                "Nach weil steht das konjugierte "
                "Verb am Ende des Nebensatzes."
            )
        }

    # B2 - Passive voice

    def generate_b2(self):

        sentences = [
            (
                "Der Lehrer erklärt die Aufgabe",
                "Die Aufgabe",
                "erklärt",
                "vom Lehrer"
            ),
            (
                "Die Studentin schreibt den Bericht",
                "Der Bericht",
                "geschrieben",
                "von der Studentin"
            ),
            (
                "Der Koch bereitet das Essen zu",
                "Das Essen",
                "zubereitet",
                "vom Koch"
            ),
            (
                "Die Firma entwickelt das Produkt",
                "Das Produkt",
                "entwickelt",
                "von der Firma"
            ),
            (
                "Der Techniker repariert den Computer",
                "Der Computer",
                "repariert",
                "vom Techniker"
            )
        ]

        active, subject, participle, agent = random.choice(
            sentences
        )

        return {
            "level": "B2",
            "topic": "Passiv",
            "question": (
                "Formuliere den Satz im Vorgangspassiv "
                f"im Präsens: {active}."
            ),
            "answers": [
                f"{subject} wird {participle}.",
                f"{subject} wird {agent} {participle}."
            ],
            "hint": "werden + Partizip II"
        }

    # C1 - Indirect speech

    def generate_c1(self):

        sentences = [
            ("Ich bin krank", "er sei krank"),
            ("Ich habe keine Zeit", "er habe keine Zeit"),
            ("Ich komme morgen", "er komme morgen"),
            ("Ich kann helfen", "er könne helfen"),
            ("Ich muss arbeiten", "er müsse arbeiten"),
            ("Ich werde studieren", "er werde studieren"),
            ("Ich weiß nichts", "er wisse nichts")
        ]

        direct, indirect = random.choice(sentences)

        return {
            "level": "C1",
            "topic": "Indirekte Rede",
            "question": (
                "Formuliere die Aussage in indirekter "
                "Rede mit Konjunktiv I: "
                f'Er sagt: "{direct}."'
            ),
            "answers": [
                f"Er sagt, {indirect}.",
                indirect
            ],
            "hint": (
                "Verwende den Konjunktiv I "
                "des konjugierten Verbs."
            )
        }

    # Select a generator according to the level

    def generate(self, level):

        generators = {
            "A1": self.generate_a1,
            "A2": self.generate_dativ,
            "B1": self.generate_b1,
            "B2": self.generate_b2,
            "C1": self.generate_c1
        }

        if level not in generators:
            raise ValueError("Ungültiges Sprachniveau.")

        return generators[level]()


# Test all language levels

if __name__ == "__main__":

    templates = QuestionTemplates()

    for level in ["A1", "A2", "B1", "B2", "C1"]:

        print(f"\n--- Niveau {level} ---")

        for i in range(3):

            exercise = templates.generate(level)

            print("\nFrage:", exercise["question"])
            print("Antwort:", exercise["answers"][0])
            print("Hinweis:", exercise["hint"])

            assert exercise["level"] == level

    print("\nDynamic template test completed!")
