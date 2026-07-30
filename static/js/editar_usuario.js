fotografia.onchange = evt => {
        const [file] = fotografia.files
        if (file) {
            img.src = URL.createObjectURL(file)
        }
}

function togglePasswordVisibility() {
    var passwordInput = document.getElementById("password");
    if (passwordInput.type === "password") {
        passwordInput.type = "text";
    } else {
        passwordInput.type = "password";
    }
}