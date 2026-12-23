
import cv2
import requests
from datetime import date
from collections import defaultdict
from face_recognition import train_model, recognize_face

API_URL = "http://127.0.0.1:5000/api/attendance/mark"
CLASS_ID = 1
REQUIRED_FRAMES = 5
PROCESS_EVERY = 3


def start_camera():

    print("Training face recognition model...")

    recognizer, label_to_registration = train_model()

    print("Model trained successfully!")

    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if not camera.isOpened():
        print("Camera could not be opened.")
        return

    marked_students = set()
    recognition_counts = defaultdict(int)

    frame_count = 0
    last_results = []

    print("Face Recognition Started. Press Q to exit.")

    try:

        while True:

            success, frame = camera.read()

            if not success:
                print("Unable to read camera frame.")
                break

            frame_count += 1

            if frame_count % PROCESS_EVERY == 0:

                last_results = recognize_face(
                    frame,
                    recognizer,
                    label_to_registration
                )

                print("Recognition results:", last_results)

                current_faces = set()

                for result in last_results:

                    registration_no = result["registration_no"]

                    if registration_no != "Unknown":

                        current_faces.add(registration_no)

                        recognition_counts[registration_no] += 1

                        if (
                            recognition_counts[registration_no] >= REQUIRED_FRAMES
                            and registration_no not in marked_students
                        ):

                            try:

                                response = requests.post(
                                    API_URL,
                                    json={
                                        "registration_no": registration_no,
                                        "class_id": CLASS_ID,
                                        "attendance_date": date.today().isoformat()
                                    },
                                    timeout=3
                                )

                                if response.ok:

                                    print(
                                        registration_no,
                                        "Attendance marked successfully!"
                                    )

                                    marked_students.add(registration_no)

                                else:

                                    print("Attendance failed:", response.text)

                            except requests.RequestException as error:

                                print("API Error:", error)

                for registration_no in list(recognition_counts.keys()):

                    if registration_no not in current_faces:
                        recognition_counts[registration_no] = 0

            display_frame = frame.copy()

            for result in last_results:

                x, y, w, h = result["location"]

                registration_no = result["registration_no"]
                confidence = result["confidence"]

                if registration_no != "Unknown":

                    color = (0, 255, 0)
                    label = registration_no

                    if registration_no in marked_students:
                        label += " - Present"

                else:

                    color = (0, 0, 255)
                    label = "Unknown Person"

                cv2.rectangle(
                    display_frame,
                    (x, y),
                    (x + w, y + h),
                    color,
                    2
                )

                cv2.putText(
                    display_frame,
                    f"{label} | Score: {confidence}",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    color,
                    2
                )

            cv2.imshow(
                "E-Attendance Face Recognition",
                display_frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    start_camera()
