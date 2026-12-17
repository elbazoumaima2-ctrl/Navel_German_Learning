import threading

from app import robot_loop


def main():

    import navel

    from robot.physical_robot import PhysicalRobot

    stop_event = threading.Event()

    print("=" * 50)
    print("NAVEL GERMAN LEARNING")
    print("Modus: Physischer Roboter")
    print("=" * 50)

    try:

        with navel.Robot() as robot:

            print("Navel SDK verbunden.")

            physical_robot = PhysicalRobot(robot)

            physical_robot.set_input_mode("voice")

            print("Sprachmodus aktiviert.")
            print("Anwendung wird gestartet ...")

            robot_loop(
                physical_robot,
                stop_event,
                physical=True
            )

    except KeyboardInterrupt:

        print("\nProgramm wird beendet.")

    except Exception as error:

        print(
            "Navel Systemfehler:",
            type(error).__name__,
            error
        )

        raise

    finally:

        stop_event.set()

        print("Navel German Learning beendet.")


if __name__ == "__main__":

    main()