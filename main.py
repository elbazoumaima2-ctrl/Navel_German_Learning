
import threading
import pygame

from robot.face import NavelFace
from robot.simulator import NavelSimulator

from games.escape_room import EscapeRoom
from games.learning_game import LearningGame
from games.daily_mission import DailyMission
from games.vision_game import VisionGame
from games.conversation import Conversation


def robot_loop(navel, stop_event):

    navel.speak(
        "Hallo! Ich bin Navel, "
        "dein persönlicher Deutschlernroboter.",
        emotion="happy"
    )

    while not stop_event.is_set():

        print("\n" + "=" * 50)
        print("NAVEL - DEUTSCH LERNEN")
        print("=" * 50)

        print("1. Escape Room")
        print("2. Personalisiertes Deutschtraining")
        print("3. Mission Alltag")
        print("4. Was siehst du? - Kameraspiel")
        print("5. Freies Gespräch")
        print("6. Beenden")

        choice = input(
            "\nDeine Auswahl: "
        ).strip()

        if stop_event.is_set():
            break

        try:

            if choice == "1":

                EscapeRoom(navel).play()

            elif choice == "2":

                LearningGame(navel).play()

            elif choice == "3":

                DailyMission(navel).play()

            elif choice == "4":

                VisionGame(navel).play()

            elif choice == "5":

                Conversation(navel).play()

            elif choice == "6":

                navel.speak(
                    "Auf Wiedersehen! Bis bald!",
                    emotion="happy"
                )

                stop_event.set()

                break

            else:

                navel.speak(
                    "Bitte wähle eine Zahl "
                    "zwischen eins und sechs."
                )

        except Exception as error:

            print("Fehler:", error)

            navel.speak(
                "Ein Fehler ist aufgetreten."
            )


def main():

    face = NavelFace()

    navel = NavelSimulator(face=face)

    stop_event = threading.Event()

    robot_thread = threading.Thread(
        target=robot_loop,
        args=(navel, stop_event),
        daemon=True
    )

    robot_thread.start()

    clock = pygame.time.Clock()

    try:

        while not stop_event.is_set():

            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    stop_event.set()

            if stop_event.is_set():
                break

            face.draw()

            pygame.display.flip()

            clock.tick(30)

    finally:

        stop_event.set()

        pygame.quit()


if __name__ == "__main__":

    main()
