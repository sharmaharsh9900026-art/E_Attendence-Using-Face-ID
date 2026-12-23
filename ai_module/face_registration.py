
import cv2
from pathlib import Path

DATASET_PATH = Path(__file__).parent / "dataset"

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


def register_student():
    registration_no = input("Enter Student Registration Number: ").strip()

    student_folder = DATASET_PATH / registration_no
    student_folder.mkdir(parents=True, exist_ok=True)

    existing_images = list(student_folder.glob("*.jpg"))
    image_count = len(existing_images)

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Camera could not be opened.")
        return

    print("Camera started.")
    print("Look at the camera and press S to capture a face.")
    print("Press Q to quit.")
    print("Target: 30 face images.")

    while image_count < 30:
        ret, frame = camera.read()

        if not ret:
            print("Unable to read camera.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(80, 80)
        )

        for (x, y, w, h) in faces:
            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

        cv2.putText(
            frame,
            f"Images Saved: {image_count}/30",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow("Student Face Registration", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("s"):
            if len(faces) == 0:
                print("No face detected. Try again.")
                continue

            x, y, w, h = max(faces, key=lambda face: face[2] * face[3])

            face_image = gray[y:y + h, x:x + w]
            face_image = cv2.resize(face_image, (200, 200))

            image_count += 1

            image_path = student_folder / f"image_{image_count}.jpg"
            cv2.imwrite(str(image_path), face_image)

            print(f"Image saved: {image_count}/30")

        elif key == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    print(f"Registration completed. Total images: {image_count}")


if __name__ == "__main__":
    register_student()
