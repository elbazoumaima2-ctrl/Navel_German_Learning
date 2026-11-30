
import cv2


class Camera:

    def __init__(self, camera_id=0):

        self.camera_id = camera_id

    def start(self):

        camera = cv2.VideoCapture(self.camera_id)

        if not camera.isOpened():

            print("Kamera konnte nicht geöffnet werden.")

            camera.release()

            return

        print("Kamera erfolgreich gestartet.")
        print("Drücke Q, um die Kamera zu schließen.")

        try:

            while True:

                success, frame = camera.read()

                if not success:

                    print("Kein Kamerabild verfügbar.")

                    break

                cv2.imshow("Navel Camera", frame)

                if cv2.waitKey(1) & 0xFF == ord("q"):

                    break

        finally:

            camera.release()

            cv2.destroyAllWindows()


if __name__ == "__main__":

    camera = Camera()

    camera.start()
