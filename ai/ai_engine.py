
import os
import json

from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()


class AIEngine:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY fehlt.")

        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            timeout=30.0
        )

        self.model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        )

    def ask(self, message):

        if isinstance(message, str):

            messages = [
                {
                    "role": "system",
                    "content": (
                        "Du bist Navel, ein freundlicher "
                        "Deutschlernroboter. "
                        "Antworte kurz, kreativ und auf Deutsch. "
                        "Wenn JSON verlangt wird, "
                        "antworte ausschließlich mit JSON."
                    )
                },
                {
                    "role": "user",
                    "content": message
                }
            ]

        elif isinstance(message, list):

            messages = message

        else:

            raise TypeError(
                "Message must be a string or a list."
            )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_completion_tokens=2048
        )

        content = response.choices[0].message.content

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Leere KI-Antwort.")

        return content

    def evaluate_answer(
        self, question, expected, answer
    ):

        prompt = f"""
        Du bist ein Deutschlehrer.

        Frage: {question}
        Erwartete Antwort: {expected}
        Antwort des Studenten: {answer}

        Akzeptiere alternative richtige Antworten.

        Antworte ausschließlich als JSON:

        {{
            "correct": true,
            "feedback": "Kurzes Feedback"
        }}
        """

        response = self.ask(prompt).strip()

        if response.startswith("```"):
            response = response.split("\n", 1)[1]
            response = response.rsplit("```", 1)[0]

        result = json.loads(response)

        if type(result.get("correct")) is not bool:
            raise ValueError("Ungültige Bewertung.")

        if not isinstance(result.get("feedback"), str):
            raise ValueError("Ungültiges Feedback.")

        return result
