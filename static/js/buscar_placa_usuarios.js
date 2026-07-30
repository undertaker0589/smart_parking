/* Búsqueda en tiempo real contra la API /buscar_placa */
document.addEventListener('DOMContentLoaded', function () {
  const input = document.getElementById('buscar-placa');
  if (!input) return;
  let timeout = null;
  input.addEventListener('input', function (e) {
    clearTimeout(timeout);
    const q = e.target.value.trim();
    timeout = setTimeout(function () {
      fetchResultados(q);
    }, 300);
  });
});

function fetchResultados(q) {
  const params = new URLSearchParams({ q });
  fetch('/buscar_placa_usuarios?' + params.toString())
    .then(response => response.json())
    .then(data => {
      const datos = data.datos || [];
      const tbody = document.getElementById('vehiculos-tbody');
      if (!tbody) return;
      if (datos.length === 0 && q === '') {
        // si no hay query vacío, no reemplazar (la página ya trajo los datos)
        return;
      }
      tbody.innerHTML = datos.map(d => `
        <tr>
          <td>${d.id}</td>
          <td>${d.placa}</td>
          <td>${d.hora_ingreso ?? ''}</td>
          <td>${d.hora_salida ?? ''}</td>
          <td>${d.precio ?? ''}</td>
          <td>${d.horas_cobradas ?? ''}</td>
          <td>${d.detalle ?? ''}</td>
          <td><a class="btn btn-outline-success btn-sm" href="/editar/${d.id}">SALIDA</a></td>
        </tr>
      `).join('');
    })
    .catch(err => {
      console.error('Error buscando placas:', err);
    });
}