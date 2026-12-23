CREATE DATABASE e_attendance;

USE e_attendance;

CREATE TABLE students (
    student_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    registration_no VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100),
    section VARCHAR(30)
);

INSERT INTO students
(name, registration_no, email, section)
VALUES
('Harsh Sharma', '12513019', 'harsh@example.com', 'BCA'),
('Budda Sai Tharun', '12517582', 'tharun@example.com', 'BCA');

SELECT * FROM students;

CREATE TABLE faculty (
    faculty_id INT PRIMARY KEY AUTO_INCREMENT,
    faculty_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE classes (
    class_id INT PRIMARY KEY AUTO_INCREMENT,
    class_name VARCHAR(100) NOT NULL,
    subject VARCHAR(100) NOT NULL,
    faculty_id INT,
    FOREIGN KEY (faculty_id) REFERENCES faculty(faculty_id)
);

CREATE TABLE attendance (
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    class_id INT NOT NULL,
    attendance_date DATE NOT NULL,
    status ENUM('Present', 'Absent') NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (class_id) REFERENCES classes(class_id)
);


CREATE TABLE face_data (
    face_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    face_encoding TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

INSERT INTO faculty (faculty_name, email, password)
VALUES
('Harsh Sharma', 'harsh@lpu.in', 'faculty123');

INSERT INTO classes (class_name, subject, faculty_id)
VALUES
('BCA AI ML - Section A', 'Data Structures', 1),
('BCA AI ML - Section A', 'Database Management System', 1),
('BCA AI ML - Section A', 'Java Programming', 1);

INSERT INTO classes (class_name, subject, faculty_id)
VALUES
('BCA AI ML - Section A', 'Data Structures', 1),
('BCA AI ML - Section A', 'Database Management System', 1),
('BCA AI ML - Section A', 'Java Programming', 1);


SELECT * FROM students;

SELECT * FROM faculty;

SELECT * FROM classes;

SELECT * FROM attendance;

SELECT * FROM face_data;

INSERT INTO attendance
(student_id, class_id, attendance_date, status)
VALUES
(1, 1, CURRENT_DATE, 'Present'),
(2, 1, CURRENT_DATE, 'Absent');


SELECT
    s.student_id,
    s.name,
    c.class_name,
    c.subject,
    a.attendance_date,
    a.status
FROM attendance a
JOIN students s
ON a.student_id = s.student_id
JOIN classes c
ON a.class_id = c.class_id;


SELECT * FROM attendance;

INSERT INTO attendance
(student_id, class_id, attendance_date, status)
VALUES
(1, 1, CURRENT_DATE, 'Present'),
(2, 1, CURRENT_DATE, 'Absent');

SELECT * FROM attendance;

SELECT
    s.name,
    s.registration_no,
    c.subject,
    a.attendance_date,
    a.status
FROM attendance a
JOIN students s
ON a.student_id = s.student_id
JOIN classes c
ON a.class_id = c.class_id;

SELECT
    s.name,
    s.registration_no,
    c.subject,
    a.attendance_date,
    a.status
FROM attendance a
JOIN students s ON a.student_id = s.student_id
JOIN classes c ON a.class_id = c.class_id
ORDER BY a.attendance_id DESC;

SELECT
    s.name,
    s.registration_no,
    c.subject,
    a.attendance_date,
    a.status
FROM attendance a
JOIN students s ON a.student_id = s.student_id
JOIN classes c ON a.class_id = c.class_id
ORDER BY a.attendance_id DESC;

SELECT
    s.name,
    s.registration_no,
    a.attendance_date,
    a.status
FROM attendance a
JOIN students s ON a.student_id = s.student_id
WHERE a.attendance_date = CURRENT_DATE
ORDER BY a.attendance_id DESC;

UPDATE attendance
SET status = 'Absent'
WHERE student_id = (
    SELECT student_id
    FROM students
    WHERE registration_no = '12517582'
)
AND class_id = 1
AND attendance_date = '2026-11-17';

SELECT
    s.name,
    s.registration_no,
    a.attendance_date,
    a.status
FROM attendance a
JOIN students s ON a.student_id = s.student_id
WHERE a.attendance_date = '2026-11-17'
AND a.class_id = 1;

SELECT
    s.registration_no,
    s.name,
    a.status,
    a.attendance_date,
    a.class_id
FROM attendance a
JOIN students s
ON a.student_id = s.student_id
WHERE a.class_id = 1
AND a.attendance_date = '2026-11-17';