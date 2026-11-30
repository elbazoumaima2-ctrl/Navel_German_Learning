
import re


class GermanRules:

    ARTICLES = {
        "tisch": "der",
        "stuhl": "der",
        "apfel": "der",
        "computer": "der",
        "schlüssel": "der",
        "hund": "der",
        "zug": "der",
        "bahnhof": "der",
        "rucksack": "der",

        "schule": "die",
        "universität": "die",
        "flasche": "die",
        "tasche": "die",
        "tasse": "die",
        "lampe": "die",
        "katze": "die",
        "wohnung": "die",
        "banane": "die",

        "buch": "das",
        "haus": "das",
        "auto": "das",
        "fenster": "das",
        "handy": "das",
        "wasser": "das",
        "kind": "das",
        "brot": "das",
        "heft": "das"
    }

    def check_article(self, question):

        text = question["question"].lower()

        if "artikel" not in text:
            return None

        match = re.search(
            r"welchen artikel hat das wort\s+[\"„']?(\w+)",
            text
        )

        if not match:
            return None

        noun = match.group(1)

        if noun not in self.ARTICLES:
            return None

        expected = self.ARTICLES[noun]

        allowed = [
            expected,
            f"{expected} {noun}"
        ]

        for answer in question["answers"]:

            answer = answer.lower().strip()
            answer = answer.rstrip(".!?")

            if answer not in allowed:

                print(
                    f"Regelfehler: "
                    f"Richtig ist '{expected} {noun}'."
                )

                return False

        return True
