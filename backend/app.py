from flask import Flask, request, jsonify
from flask_cors import CORS
from database import get_db_connection
import sys
from pathlib import Path

app = Flask(__name__)
CORS(app)

AI_MODULE_PATH = Path(__file__).resolve().parent.parent / "ai_module"
sys.path.insert(0, str(AI_MODULE_PATH.parent))

from ai_module.face_recognition import train_model, recognize_face

recognizer, label_to_registration = train_model()

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "E-Attendance with Face ID API is Running!"
    })


@app.route("/api/recognize", methods=["POST"])
def recognize():

    import cv2
    import numpy as np

    file = request.files.get("image")
    if not file:
        return jsonify({"success": False, "message": "Image missing"}), 400

    image_bytes = np.frombuffer(file.read(), np.uint8)
    frame = cv2.imdecode(image_bytes, cv2.IMREAD_COLOR)

    if frame is None:
        return jsonify({"success": False, "message": "Invalid image"}), 400

    results = recognize_face(frame, recognizer, label_to_registration)

    recognized = []

    for result in results:
        registration_no = result["registration_no"]
        x, y, w, h = result["location"]

        if registration_no != "Unknown":
            recognized.append({
                "registration_no": registration_no,
                "location": [x, y, w, h],
                "confidence": result["confidence"]
            })

    return jsonify({
        "success": True,
        "faces": recognized
    })


@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM faculty WHERE email = %s AND password = %s",
            (data.get("email"), data.get("password"))
        )

        faculty = cursor.fetchone()

        if faculty:
            return jsonify({
                "success": True,
                "message": "Login Successful",
                "faculty_id": faculty["faculty_id"],
                "name": faculty["faculty_name"]
            })

        return jsonify({
            "success": False,
            "message": "Invalid Email or Password"
        }), 401

    finally:
        cursor.close()
        connection.close()


@app.route("/api/students", methods=["GET"])
def get_students():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM students")
        return jsonify(cursor.fetchall())

    finally:
        cursor.close()
        connection.close()


@app.route("/api/classes", methods=["GET"])
def get_classes():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM classes")
        return jsonify(cursor.fetchall())

    finally:
        cursor.close()
        connection.close()


@app.route("/api/attendance", methods=["GET"])
def get_attendance():

    class_id = request.args.get("class_id", type=int)
    attendance_date = request.args.get("date")

    if not class_id or not attendance_date:
        return jsonify({"success": False, "message": "Class and date required"}), 400

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT s.student_id, s.registration_no, s.name,
            COALESCE(a.status, 'Pending') AS status
            FROM students s
            LEFT JOIN attendance a
            ON a.student_id = s.student_id
            AND a.class_id = %s
            AND a.attendance_date = %s
            ORDER BY s.name
        """, (class_id, attendance_date))

        return jsonify(cursor.fetchall())

    finally:
        cursor.close()
        connection.close()


@app.route("/api/attendance/mark", methods=["POST"])
def mark_attendance():

    data = request.get_json(silent=True) or {}

    registration_no = data.get("registration_no")
    class_id = data.get("class_id")
    attendance_date = data.get("attendance_date")

    if not registration_no or not class_id or not attendance_date:
        return jsonify({"success": False, "message": "Required information missing"}), 400

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT student_id FROM students WHERE registration_no = %s",
            (registration_no,)
        )

        student = cursor.fetchone()

        if not student:
            return jsonify({"success": False, "message": "Student not found"}), 404

        cursor.execute("""
            SELECT attendance_id FROM attendance
            WHERE student_id = %s AND class_id = %s AND attendance_date = %s
        """, (student["student_id"], class_id, attendance_date))

        existing = cursor.fetchone()

        if existing:
            cursor.execute("""
                UPDATE attendance SET status = 'Present'
                WHERE attendance_id = %s
            """, (existing["attendance_id"],))
        else:
            cursor.execute("""
                INSERT INTO attendance
                (student_id, class_id, attendance_date, status)
                VALUES (%s, %s, %s, 'Present')
            """, (student["student_id"], class_id, attendance_date))

        connection.commit()

        return jsonify({"success": True, "message": "Attendance marked successfully!"})

    except Exception as error:
        connection.rollback()
        return jsonify({"success": False, "message": str(error)}), 500

    finally:
        cursor.close()
        connection.close()


@app.route("/api/attendance/finalize", methods=["POST"])
def finalize_attendance():

    data = request.get_json(silent=True) or {}

    class_id = data.get("class_id")
    attendance_date = data.get("attendance_date")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            INSERT INTO attendance
            (student_id, class_id, attendance_date, status)
            SELECT s.student_id, %s, %s, 'Absent'
            FROM students s
            LEFT JOIN attendance a
            ON a.student_id = s.student_id
            AND a.class_id = %s
            AND a.attendance_date = %s
            WHERE a.attendance_id IS NULL
        """, (class_id, attendance_date, class_id, attendance_date))

        connection.commit()

        return jsonify({"success": True, "message": "Attendance finalized successfully!"})

    except Exception as error:
        connection.rollback()
        return jsonify({"success": False, "message": str(error)}), 500

    finally:
        cursor.close()
        connection.close()


@app.route("/api/dashboard", methods=["GET"])
def dashboard_data():

    class_id = request.args.get("class_id", type=int)
    attendance_date = request.args.get("date")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT COUNT(*) AS total FROM students")
        total = cursor.fetchone()["total"]

        present = 0

        if class_id and attendance_date:
            cursor.execute("""
                SELECT COUNT(DISTINCT student_id) AS total
                FROM attendance
                WHERE class_id = %s AND attendance_date = %s
                AND status = 'Present'
            """, (class_id, attendance_date))

            present = cursor.fetchone()["total"]

        return jsonify({
            "total_students": total,
            "present_students": present,
            "absent_students": total - present
        })

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    app.run(debug=True, port=5000)