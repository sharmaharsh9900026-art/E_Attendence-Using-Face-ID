const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email = document.getElementById("facultyId").value.trim();
    const password = document.getElementById("password").value.trim();

    const message = document.getElementById("message");

    if (email === "" || password === "") {
        message.textContent = "Please fill all fields.";
        message.style.color = "red";
        return;
    }

    try {

        const response = await fetch("http://127.0.0.1:5000/api/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        const data = await response.json();

        if (response.ok) {

            message.textContent = "Login Successful!";
            message.style.color = "green";

            localStorage.setItem("faculty_id", data.faculty_id);
            localStorage.setItem("faculty_name", data.name);

            setTimeout(function() {
                window.location.href = "dashboard.html";
            }, 1000);

        } else {

            message.textContent = data.message;
            message.style.color = "red";

        }

    } catch (error) {

        message.textContent = "Server connection failed!";
        message.style.color = "red";

    }

});