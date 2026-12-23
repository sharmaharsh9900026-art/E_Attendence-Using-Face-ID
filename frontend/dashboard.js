document.addEventListener("DOMContentLoaded", function () {

    const facultyId = localStorage.getItem("faculty_id");
    const facultyName = localStorage.getItem("faculty_name");

    const API_URL = "http://127.0.0.1:5000";

    if (!facultyId) {
        window.location.href = "login.html";
        return;
    }

    document.getElementById("welcomeMessage").textContent =
        "Welcome, " + facultyName + "!";

    loadClasses();

    async function loadClasses() {

        try {

            const response = await fetch(`${API_URL}/api/classes`);

            const classes = await response.json();

            const classSelect = document.getElementById("classSelect");

            classes.forEach(item => {

                const option = document.createElement("option");

                option.value = item.class_id;

                option.textContent =
                    item.class_name + " - " + item.subject;

                classSelect.appendChild(option);

            });

        } catch (error) {

            alert("Unable to load classes.");

        }

    }

    async function loadDashboard(classId, date) {

        try {

            const response = await fetch(
                `${API_URL}/api/dashboard?class_id=${classId}&date=${date}`
            );

            const data = await response.json();

            document.getElementById("totalStudents").textContent =
                data.total_students;

            document.getElementById("presentStudents").textContent =
                data.present_students;

            document.getElementById("absentStudents").textContent =
                data.absent_students;

        } catch (error) {

            alert("Unable to load dashboard data.");

        }

    }

    document.getElementById("startAttendance")
        .addEventListener("click", function () {

            const selectedClass =
                document.getElementById("classSelect").value;

            const selectedDate =
                document.getElementById("attendanceDate").value;

            if (!selectedClass || !selectedDate) {

                alert("Please select class and date.");

                return;

            }

            localStorage.setItem("selected_class", selectedClass);

            localStorage.setItem("selected_date", selectedDate);

            loadDashboard(selectedClass, selectedDate);

            window.location.href = "attendance.html";

        });

    document.getElementById("logoutButton")
        .addEventListener("click", function () {

            localStorage.removeItem("faculty_id");

            localStorage.removeItem("faculty_name");

            window.location.href = "login.html";

        });

});