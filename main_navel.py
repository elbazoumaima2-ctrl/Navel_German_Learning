
import threading

from app import robot_loop


def main():

    import navel

    from robot.physical_robot import PhysicalRobot

    stop_event = threading.Event()

    print("Navel German Learning wird gestartet ...")

    with navel.Robot() as robot:

        physical_robot = PhysicalRobot(robot)

        try:

            robot_loop(
                physical_robot,
                stop_event,
                physical=True
            )

        except KeyboardInterrupt:

            print("\nProgramm wird beendet.")

        finally:

            stop_event.set()


if __name__ == "__main__":
    main()
