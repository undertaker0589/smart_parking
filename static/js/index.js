const menu = document.getElementById("menu");
const sidebar = document.getElementById("sidebar");
const main = document.getElementById("main");

menu.addEventListener("click", () => {
    if (window.innerWidth <= 991) {
        sidebar.classList.toggle('open');
        if (main) {
            main.classList.toggle('inert');
        }
    } else {
        sidebar.classList.toggle('menu-toggle');
        if (main) {
            main.classList.toggle('menu-toggle');
        }
    }
});

window.addEventListener('resize', () => {
    if (window.innerWidth > 991) {
        sidebar.classList.remove('open');
        if (main) {
            main.classList.remove('inert');
        }
    }
});

// --- Mejoras para el modal de usuarios: vista previa de imagen, toggle contraseña y validación ---
document.addEventListener('DOMContentLoaded', () => {
  // Vista previa de imagen
  const fotoInput = document.getElementById('fotografia');
  const preview = document.getElementById('user-image-preview');
  if (fotoInput && preview) {
    fotoInput.addEventListener('change', (e) => {
      const file = e.target.files[0];
      if (file && file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = (ev) => {
          preview.src = ev.target.result;
          preview.classList.remove('d-none');
        };
        reader.readAsDataURL(file);
      } else {
        preview.src = '#';
        preview.classList.add('d-none');
      }
    });
  }

  // Toggle mostrar/ocultar contraseña
  const togglePass = document.getElementById('toggle-password');
  const passwordInput = document.getElementById('password');
  if (togglePass && passwordInput) {
    togglePass.addEventListener('click', () => {
      if (passwordInput.type === 'password') {
        passwordInput.type = 'text';
        togglePass.textContent = 'Ocultar';
        togglePass.setAttribute('aria-pressed', 'true');
      } else {
        passwordInput.type = 'password';
        togglePass.textContent = 'Mostrar';
        togglePass.setAttribute('aria-pressed', 'false');
      }
    });
  }
});
//--total precio por turnos --//
total__Precio();
function total__Precio(){
 $.ajax({
    url: "http://127.0.0.1:5000//api/caja_usuario/{{usuario_id}}",
    type:"GET"
 }).done(function(resp){
    $("#total_precio").text(parseFloat(resp["totalp"]).toLocaleString());
 })
};