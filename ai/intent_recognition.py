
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

    # German numbers for voice recognition

    GERMAN_DIGITS = {
        "null": "0",
        "eins": "1",
        "ein": "1",
        "zwei": "2",
        "zwo": "2",
        "drei": "3",
        "vier": "4",
        "fünf": "5",
        "fuenf": "5",
        "sechs": "6",
        "sieben": "7",
        "acht": "8",
        "neun": "9"
    }

    DIGIT_WORDS = {
        "0": "null",
        "1": "eins",
        "2": "zwei",
        "3": "drei",
        "4": "vier",
        "5": "fünf",
        "6": "sechs",
        "7": "sieben",
        "8": "acht",
        "9": "neun"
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

    @classmethod
    def normalize_student_id(cls, text):

        if not text:
            return None

        text = unicodedata.normalize("NFKC", text)
        text = text.strip().lower()

        # Preserve compatibility with existing IDs

        if re.fullmatch(r"[a-f0-9]{12}", text):
            return text

        text = cls.normalize(text)

        # Remove common introductory phrases

        prefixes = [
            "meine lern id lautet ",
            "meine lern id ist ",
            "meine lernid lautet ",
            "meine lernid ist ",
            "meine id lautet ",
            "meine id ist ",
            "meine nummer lautet ",
            "meine nummer ist ",
            "meine studentennummer ist ",
            "die id lautet ",
            "die id ist ",
            "lern id ",
            "lernid ",
            "id "
        ]

        for prefix in prefixes:

            if text.startswith(prefix):
                text = text[len(prefix):].strip()
                break

        digits = []

        for token in text.split():

            if re.fullmatch(r"[0-9]+", token):

                digits.append(token)

            elif token in cls.GERMAN_DIGITS:

                digits.append(cls.GERMAN_DIGITS[token])

            else:

                # Reject unexpected or ambiguous words

                return None

        student_id = "".join(digits)

        # Validate the new six-digit ID

        if re.fullmatch(r"[1-9][0-9]{5}", student_id):

            return student_id

        return None

    @classmethod
    def format_student_id_for_speech(cls, student_id):

        student_id = str(student_id).strip()

        if not re.fullmatch(r"[1-9][0-9]{5}", student_id):

            raise ValueError("Ungültige numerische Lern-ID.")

        return ", ".join(
            cls.DIGIT_WORDS[digit]
            for digit in student_id
        )


# Test intent recognition and student IDs

if __name__ == "__main__":

    examples = [
        "482619",
        "4 8 2 6 1 9",
        "4, 8, 2, 6, 1, 9",
        "Vier acht zwei sechs eins neun",
        "Meine ID ist 482619.",
        "Meine Lern-ID lautet vier acht zwei sechs eins neun.",
        "vier 8 zwei 6 eins 9",
        "48261",
        "4826197",
        "Ich weiß meine ID nicht",
        "a8f3c92b1d45"
    ]

    print("Student ID recognition:\n")

    for example in examples:

        result = IntentRecognition.normalize_student_id(
            example
        )

        print(f"{example} -> {result}")

    print("\nSpoken ID:")

    spoken_id = IntentRecognition.format_student_id_for_speech(
        "482619"
    )

    print(spoken_id)

    # Verify correct IDs

    for example in examples[:7]:

        assert IntentRecognition.normalize_student_id(
            example
        ) == "482619"

    # Verify invalid IDs

    for example in examples[7:10]:

        assert IntentRecognition.normalize_student_id(
            example
        ) is None

    # Verify old ID compatibility

    assert IntentRecognition.normalize_student_id(
        "a8f3c92b1d45"
    ) == "a8f3c92b1d45"

    # Verify spoken ID formatting

    assert spoken_id == "vier, acht, zwei, sechs, eins, neun"

    # Verify existing game commands

    assert IntentRecognition.recognize(
        "Kannst du mir einen Tipp geben?"
    ) == "hint"

    assert IntentRecognition.recognize(
        "Stopp"
    ) == "stop"

    assert IntentRecognition.recognize(
        "Kannst du das wiederholen?"
    ) == "repeat"

    assert IntentRecognition.recognize(
        "Ich möchte weitermachen"
    ) == "continue"

    print("\nAll tests passed!")
