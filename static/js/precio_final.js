 function validarHoras(event) {
            const horaIngreso = document.getElementById('hora_ingreso').value;
            const horaSalida = document.getElementById('hora_salida').value;
            const errorMessage = document.getElementById('error_message');
            
            if (!horaIngreso || !horaSalida) {
                errorMessage.textContent = '⚠️ Por favor completa las dos horas';
                errorMessage.style.display = 'block';
                event.preventDefault();
                return false;
            }
            
            const ingresoTime = new Date(horaIngreso).getTime();
            const salidaTime = new Date(horaSalida).getTime();
            
            if (salidaTime <= ingresoTime) {
                errorMessage.textContent = '❌ Error: La hora de salida debe ser mayor a la hora de ingreso';
                errorMessage.style.display = 'block';
                event.preventDefault();
                return false;
            }
            
            errorMessage.style.display = 'none';
            return true;
        }