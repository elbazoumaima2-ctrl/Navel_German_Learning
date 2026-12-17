import re
import unicodedata


class IntentRecognition:

    COMMANDS = {

        "stop": [
            "stop",
            "stopp",
            "exit",
            "beenden",
            "aufhören",
            "spiel beenden",
            "das spiel beenden",
            "ich möchte aufhören",
            "ich möchte das spiel verlassen",
            "ich möchte das spiel beenden",
            "ich will nicht mehr spielen",
            "lass uns aufhören",
            "zurück zum hauptmenü",
            "zurück zum menü"
        ],

        "hint": [
            "tipp",
            "hinweis",
            "hilfe",
            "hilf mir",
            "gib mir einen tipp",
            "gib mir einen hinweis",
            "kannst du mir helfen",
            "kannst du mir einen tipp geben",
            "kannst du mir einen hinweis geben",
            "ich brauche einen tipp",
            "ich brauche hilfe",
            "ich möchte einen tipp"
        ],

        "repeat": [
            "wiederholen",
            "noch einmal",
            "noch mal",
            "nochmal",
            "bitte wiederholen",
            "wiederhole die frage",
            "kannst du das wiederholen",
            "kannst du die frage wiederholen",
            "kannst du die frage noch einmal sagen",
            "kannst du das noch einmal sagen",
            "ich habe die frage nicht verstanden"
        ],

        "continue": [
            "weiter",
            "weitermachen",
            "lass uns weitermachen",
            "ich möchte weitermachen",
            "nächste frage",
            "nächstes rätsel",
            "ich bin bereit"
        ]
    }

    @staticmethod
    def normalize(text):

        if not text:
            return ""

        text = unicodedata.normalize("NFKC", text)
        text = text.lower()

        text = re.sub(r"[^\w\s]", " ", text)

        text = re.sub(
            r"\b(bitte|gerne|jetzt|mal)\b",
            " ",
            text
        )

        text = re.sub(r"\s+", " ", text)

        return text.strip()

    @classmethod
    def recognize(cls, text, allowed=None):

        normalized = cls.normalize(text)

        if not normalized:
            return "empty"

        if allowed is None:
            allowed = cls.COMMANDS.keys()

        for intent, phrases in cls.COMMANDS.items():

            if intent not in allowed:
                continue

            for phrase in phrases:

                if normalized == cls.normalize(phrase):
                    return intent

        return "answer"