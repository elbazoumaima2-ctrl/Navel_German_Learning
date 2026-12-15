
import cv2


class NavelCamera:

    def capture(self):
        from navel import HeadCamera

        with HeadCamera() as camera:

            frame = camera.get_frame(timeout_ms=500)

            if frame is None:
                return None

            image = frame.data

            return cv2.cvtColor(
                image,
                cv2.COLOR_RGB2BGR
            )


def main():

    camera = NavelCamera()
    image = camera.capture()

    if image is not None:
        cv2.imwrite("navel_camera_test.jpg", image)
        print("Kameratest erfolgreich.")
    else:
        print("Kein Kamerabild verfügbar.")


if __name__ == "__main__":
    main()
