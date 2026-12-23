import cv2
import numpy as np
from pathlib import Path

FACE_SIZE = (200, 200)
CONFIDENCE_THRESHOLD = 65

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


def preprocess_face(image):

    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    image = cv2.resize(image, FACE_SIZE)

    return image


def train_model(dataset_path=None):

    if dataset_path is None:
        dataset_path = Path(__file__).parent / "dataset"

    dataset = Path(dataset_path)

    if not dataset.exists():
        raise FileNotFoundError("Dataset folder not found.")

    recognizer = cv2.face.LBPHFaceRecognizer_create(
        radius=1,
        neighbors=8,
        grid_x=8,
        grid_y=8
    )

    training_images = []
    labels = []
    label_to_registration = {}

    label = 0

    for student_folder in sorted(dataset.iterdir()):

        if not student_folder.is_dir():
            continue

        image_paths = list(student_folder.glob("*.jpg"))

        if not image_paths:
            continue

        label += 1
        registration_no = student_folder.name

        label_to_registration[label] = registration_no

        for image_path in image_paths:

            image = cv2.imread(
                str(image_path),
                cv2.IMREAD_GRAYSCALE
            )

            if image is None:
                continue

            image = preprocess_face(image)

            training_images.append(image)
            labels.append(label)

    if len(training_images) == 0:
        raise ValueError("No training images found.")

    recognizer.train(
        training_images,
        np.array(labels, dtype=np.int32)
    )

    print("Total training images:", len(training_images))
    print("Total students:", len(label_to_registration))

    return recognizer, label_to_registration


def recognize_face(frame, recognizer, label_to_registration):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=6,
        minSize=(100, 100)
    )

    results = []

    for (x, y, w, h) in faces:

        face_image = gray[y:y + h, x:x + w]
        face_image = preprocess_face(face_image)

        predicted_label, confidence = recognizer.predict(face_image)

        if confidence <= CONFIDENCE_THRESHOLD:
            registration_no = label_to_registration.get(
                predicted_label,
                "Unknown"
            )
        else:
            registration_no = "Unknown"

        results.append({
            "registration_no": registration_no,
            "confidence": round(float(confidence), 2),
            "location": (int(x), int(y), int(w), int(h))
        })

    return results