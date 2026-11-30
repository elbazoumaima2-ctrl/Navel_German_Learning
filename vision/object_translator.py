
from ai.ai_engine import AIEngine


class ObjectTranslator:

    def __init__(self):

        self.ai = AIEngine()
        self.cache = {}

    def translate(self, object_name):

        object_name = object_name.strip().lower()

        if object_name in self.cache:

            return self.cache[object_name]

        prompt = f"""
        Übersetze diesen englischen Objektnamen
        ins Deutsche:

        {object_name}

        Regeln:
        - Verwende den bestimmten Artikel.
        - Verwende den Singular.
        - Achte auf das richtige Geschlecht.
        - Gib nur den Artikel und das Wort zurück.
        - Keine Erklärung.

        Beispiel:
        book = das Buch
        """

        try:

            result = self.ai.ask(prompt).strip()

            self.cache[object_name] = result

            return result

        except Exception as error:

            print("Übersetzungsfehler:", error)

            return object_name


if __name__ == "__main__":

    translator = ObjectTranslator()

    objects = [
        "book",
        "bottle",
        "cup",
        "couch",
        "chair",
        "laptop",
        "apple"
    ]

    for obj in objects:

        print(
            obj,
            "->",
            translator.translate(obj)
        )
