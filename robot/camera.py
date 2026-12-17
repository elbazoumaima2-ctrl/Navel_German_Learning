import cv2


class NavelCamera:

    def __init__(self):

        self.timeout_ms = 500

    def capture(self):

        try:

            from navel import HeadCamera

            with HeadCamera() as camera:

                frame = camera.get_frame(
                    timeout_ms=self.timeout_ms
                )

                if frame is None:

                    print("Kein Kamerabild verfügbar.")

                    return None

                image = frame.data

                if image is None or image.size == 0:

                    print("Ungültiges Kamerabild.")

                    return None

                # Convert RGB to OpenCV BGR
                image = cv2.cvtColor(
                    image,
                    cv2.COLOR_RGB2BGR
                )

                return image

        except Exception as error:

            print(
                "Navel Kamerafehler:",
                type(error).__name__,
                error
            )

            return None


# Standalone physical camera test

def main():

    camera = NavelCamera()

    image = camera.capture()

    if image is not None:

        saved = cv2.imwrite(
            "navel_camera_test.jpg",
            image
        )

        if saved:

            print("Kameratest erfolgreich.")

        else:

            print("Bild konnte nicht gespeichert werden.")

    else:

        print("Kein Kamerabild verfügbar.")


if __name__ == "__main__":

    main()