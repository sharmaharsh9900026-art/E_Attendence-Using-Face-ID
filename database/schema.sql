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