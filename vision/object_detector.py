
import cv2

from ultralytics import YOLO
from PIL import Image, ImageDraw, ImageFont
import numpy as np

from vision.object_translator import ObjectTranslator


class ObjectDetector:

    def __init__(self):

        self.model = YOLO("yolo11n.pt")
        self.translator = ObjectTranslator()

        self.font = ImageFont.truetype(
            "C:/Windows/Fonts/arial.ttf",
            22
        )

    def detect(self, frame):

        results = self.model(
            frame,
            conf=0.5,
            verbose=False
        )

        objects = []

        image = Image.fromarray(
            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        )

        draw = ImageDraw.Draw(image)

        for result in results:

            for box in result.boxes:

                class_id = int(box.cls[0])

                english_name = self.model.names[class_id]

                german_name = self.translator.translate(
                    english_name
                )

                if german_name not in objects:

                    objects.append(german_name)

                x1, y1, x2, y2 = map(
                    int, box.xyxy[0].tolist()
                )

                # Draw object bounding box

                draw.rectangle(
                    (x1, y1, x2, y2),
                    outline=(100, 230, 210),
                    width=3
                )

                # Display German label

                text = german_name

                text_y = max(0, y1 - 30)

                bounds = draw.textbbox(
                    (x1, text_y),
                    text,
                    font=self.font
                )

                draw.rectangle(
                    bounds,
                    fill=(100, 230, 210)
                )

                draw.text(
                    (x1, text_y),
                    text,
                    font=self.font,
                    fill=(0, 0, 0)
                )

        annotated_frame = cv2.cvtColor(
            np.array(image),
            cv2.COLOR_RGB2BGR
        )

        return objects, annotated_frame

    def start(self):

        camera = cv2.VideoCapture(0)

        if not camera.isOpened():

            print("Kamera konnte nicht geöffnet werden.")

            camera.release()

            return

        previous_objects = []

        print("Deutsche Objekterkennung gestartet.")
        print("Drücke Q zum Beenden.")

        try:

            while True:

                success, frame = camera.read()

                if not success:
                    break

                objects, annotated_frame = self.detect(frame)

                if set(objects) != set(previous_objects):

                    print("Ich sehe:", objects)

                    previous_objects = objects

                cv2.imshow(
                    "Navel - Deutsche Objekterkennung",
                    annotated_frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):

                    break

        finally:

            camera.release()
            cv2.destroyAllWindows()


if __name__ == "__main__":

    detector = ObjectDetector()

    detector.start()
