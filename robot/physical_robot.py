
from robot.interface import RobotInterface
from robot.microphone import NavelMicrophone


class PhysicalRobot(RobotInterface):

    def __init__(self, robot):
        self.robot = robot
        self.microphone = NavelMicrophone()

    def speak(self, text, emotion="neutral"):
        self.set_emotion(emotion)
        print(f"Navel: {text}")
        self.robot.say(text)

    def set_emotion(self, emotion):

        expressions = {
            "neutral": {"neutral": 1.0},
            "happy": {"happy": 1.0},
            "sad": {"sad": 1.0},
            "surprise": {"surprise": 1.0},
            "anger": {"anger": 1.0},
            "smile": {"smile": 1.0},
            "thinking": {"neutral": 1.0},
            "listening": {"neutral": 1.0}
        }

        expression = expressions.get(
            emotion, {"neutral": 1.0}
        )

        self.robot.head_facial_expression(**expression)

    def listen(self):
        self.set_emotion("listening")

        try:
            return self.microphone.listen()
        finally:
            self.set_emotion("neutral")


def main():
    import navel

    with navel.Robot() as robot:

        navel_robot = PhysicalRobot(robot)

        navel_robot.speak(
            "Hallo! Ich bin Navel, "
            "dein persönlicher Deutschlernroboter.",
            emotion="happy"
        )

        navel_robot.speak("Wie heißt du?")

        name = navel_robot.listen()

        navel_robot.speak(
            f"Schön, dich kennenzulernen, {name}!",
            emotion="happy"
        )


if __name__ == "__main__":
    main()
