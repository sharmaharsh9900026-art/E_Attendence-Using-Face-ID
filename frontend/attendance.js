const camera = document.getElementById("camera");
const startCamera = document.getElementById("startCamera");
const stopCamera = document.getElementById("stopCamera");
const confirmAttendance = document.getElementById("confirmAttendance");
const attendanceTable = document.getElementById("attendanceTable");

const API_URL = "http://127.0.0.1:5000";

const CLASS_ID = localStorage.getItem("selected_class");
const ATTENDANCE_DATE = localStorage.getItem("selected_date");

let cameraStream = null;
let recognitionRunning = false;
let processing = false;

let recognitionCounts = {};
let markedStudents = new Set();

const wrapper = document.createElement("div");

wrapper.style.position = "relative";
wrapper.style.width = "fit-content";
wrapper.style.maxWidth = "100%";

camera.parentNode.insertBefore(wrapper, camera);
wrapper.appendChild(camera);

camera.style.display = "block";
camera.style.maxWidth = "100%";

const overlay = document.createElement("canvas");

overlay.style.position = "absolute";
overlay.style.top = "0";
overlay.style.left = "0";
overlay.style.width = "100%";
overlay.style.height = "100%";
overlay.style.pointerEvents = "none";

wrapper.appendChild(overlay);

const ctx = overlay.getContext("2d");

if (!CLASS_ID || !ATTENDANCE_DATE) {
    alert("Please select class and date first.");
    window.location.href = "dashboard.html";
}

document.getElementById("classInfo").textContent =
    "Selected Class ID: " + CLASS_ID + " | Date: " + ATTENDANCE_DATE;


async function loadAttendance() {

    try {

        const response = await fetch(
            `${API_URL}/api/attendance?class_id=${CLASS_ID}&date=${ATTENDANCE_DATE}`
        );

        const students = await response.json();

        attendanceTable.innerHTML = "";

        students.forEach(student => {

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${student.registration_no}</td>
                <td>${student.name}</td>
                <td>${student.status}</td>
            `;

            attendanceTable.appendChild(row);

            if (student.status === "Present") {
                markedStudents.add(student.registration_no);
            }

        });

    } catch (error) {

        console.error(error);
        alert("Unable to load attendance.");

    }
}


function updateCameraOverlay(faces) {

    overlay.width = camera.videoWidth;
    overlay.height = camera.videoHeight;

    ctx.clearRect(0, 0, overlay.width, overlay.height);

    faces.forEach(face => {

        const [x, y, w, h] = face.location;

        ctx.strokeStyle = "lime";
        ctx.lineWidth = 3;

        ctx.strokeRect(x, y, w, h);

        ctx.fillStyle = "lime";
        ctx.font = "bold 16px Arial";

        ctx.fillText(
            face.registration_no,
            x,
            y > 20 ? y - 8 : y + 20
        );

    });

}


async function processFrame() {

    if (!recognitionRunning || processing) return;

    processing = true;

    try {

        const canvas = document.createElement("canvas");

        canvas.width = camera.videoWidth;
        canvas.height = camera.videoHeight;

        const frameContext = canvas.getContext("2d");

        frameContext.drawImage(
            camera,
            0,
            0,
            canvas.width,
            canvas.height
        );

        const blob = await new Promise(resolve => {
            canvas.toBlob(resolve, "image/jpeg", 0.8);
        });

        if (!blob) return;

        const formData = new FormData();

        formData.append("image", blob, "frame.jpg");

        const response = await fetch(
            `${API_URL}/api/recognize`,
            {
                method: "POST",
                body: formData
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Recognition failed");
        }

        const faces = result.faces || [];

        updateCameraOverlay(faces);

        const currentStudents = new Set();

        for (const face of faces) {

            const registrationNo = face.registration_no;

            if (markedStudents.has(registrationNo)) continue;

            currentStudents.add(registrationNo);

            recognitionCounts[registrationNo] =
                (recognitionCounts[registrationNo] || 0) + 1;

            if (recognitionCounts[registrationNo] >= 3) {

                const markResponse = await fetch(
                    `${API_URL}/api/attendance/mark`,
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            registration_no: registrationNo,
                            class_id: Number(CLASS_ID),
                            attendance_date: ATTENDANCE_DATE
                        })
                    }
                );

                const markResult = await markResponse.json();

                if (markResponse.ok && markResult.success) {

                    markedStudents.add(registrationNo);

                    delete recognitionCounts[registrationNo];

                    await loadAttendance();

                    alert(registrationNo + " marked Present!");

                }

            }

        }

        Object.keys(recognitionCounts).forEach(registrationNo => {

            if (!currentStudents.has(registrationNo)) {
                recognitionCounts[registrationNo] = 0;
            }

        });

    } catch (error) {

        console.error("Recognition error:", error);

    } finally {

        processing = false;

    }

}


async function recognitionLoop() {

    if (!recognitionRunning) return;

    await processFrame();

    if (recognitionRunning) {
        setTimeout(recognitionLoop, 700);
    }

}


startCamera.addEventListener("click", async function () {

    try {

        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: 640,
                height: 480
            },
            audio: false
        });

        camera.srcObject = cameraStream;

        await camera.play();

        recognitionRunning = true;

        recognitionLoop();

    } catch (error) {

        console.error(error);
        alert("Unable to start camera.");

    }

});


stopCamera.addEventListener("click", function () {

    recognitionRunning = false;

    if (cameraStream) {

        cameraStream.getTracks().forEach(track => track.stop());

        camera.srcObject = null;

        cameraStream = null;

    }

    ctx.clearRect(0, 0, overlay.width, overlay.height);

});


confirmAttendance.addEventListener("click", async function () {

    const confirmAction = confirm(
        "Are you sure? All unmarked students will be marked Absent."
    );

    if (!confirmAction) return;

    recognitionRunning = false;

    try {

        const response = await fetch(
            `${API_URL}/api/attendance/finalize`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    class_id: Number(CLASS_ID),
                    attendance_date: ATTENDANCE_DATE
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message);
        }

        alert(result.message);

        await loadAttendance();

    } catch (error) {

        console.error(error);

        alert(error.message || "Unable to finalize attendance.");

    }

});


loadAttendance();