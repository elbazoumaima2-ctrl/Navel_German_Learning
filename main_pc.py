
import threading
import pygame

from robot.face import NavelFace
from robot.simulator import NavelSimulator
from app import robot_loop


def main():

    face = NavelFace()
    navel = NavelSimulator(face=face)

    stop_event = threading.Event()

    def worker():
        try:
            robot_loop(
                navel,
                stop_event,
                physical=False
            )
        finally:
            stop_event.set()

    robot_thread = threading.Thread(
        target=worker,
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
