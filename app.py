from functools import wraps

from flask import Flask, jsonify
from flask import render_template, send_from_directory, url_for, redirect, request, session
from flask_mysqldb import MySQL
from datetime import datetime
import os
import json

app = Flask(__name__)
app.secret_key= 'mysecretkey'

mysql= MySQL()
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_PORT'] = 3306
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'smart_parking'
mysql.init_app(app)

# Decoradores para proteger rutas
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('index'))
        if session.get('id_rol') != 'ADMIN':
            return redirect(url_for('index'))  # or a forbidden page
        return f(*args, **kwargs)
    return decorated_function

def user_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('index'))
        if session.get('id_rol') != 'USER':
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Constantes para la lógica de cobro y capacidad del parqueadero de la app web smart parking
MAX_PUESTOS = 100  # capacidad total del parqueadero
TARIFA_POR_HORA = 2000  # cobro de hora en pesos colombianos
MIN_HORAS = 1  # mínimo a cobrar en horas

@app.template_filter('datetimeformat')
def datetimeformat(value, fmt='%d/%m/%Y %H:%M'):
    if value is None:
        return ''
    if isinstance(value, datetime):
        return value.strftime(fmt)
    try:
        return datetime.fromisoformat(str(value)).strftime(fmt)
    except Exception:
        return str(value) 


# ruta pra iniciar sesión en la aplicación
@app.route('/')
def index():
    return render_template('login.html')

# ruta para cerrar sesión en la aplicación web
@app.route('/logout')
def logout():
    session.pop('logueado', None)
    session.pop('id', None)
    session.pop('id_rol', None)
    session.pop('nombre', None)
    session.pop('apellido', None)
    session.pop('username', None)
    session.pop('imagen', None)
    return redirect(url_for('index'))

#ruta para vizualizar archivos estáticos como imágenes
@app.route('/img/<imagen>')
def imagen(imagen):
    return send_from_directory(os.path.join('static/img'), imagen)

# Ruta para la página principal del administrador
@app.route('/index_administrador')
@admin_required
def index_administrador():
     if "username" in session:
      return render_template('administrador/index_administrador.html')

# Ruta para la página de usuarios
@app.route('/usuarios_administrador')
@admin_required
def usuarios_administrador():
   if "username" in session:
    conexion= mysql.connection
    cursor= conexion.cursor()
    cursor.execute("SELECT * FROM usuarios")
    usuario= cursor.fetchall()
    conexion.commit()
    return render_template('administrador/usuarios_administrador.html', usuarios=usuario)

# ruta para agregar un nuevo usuario
@app.route('/register', methods=['POST'])
@admin_required
def register():
   if "username" in session:
    if request.method== 'POST':
        nombre= request.form['nombre']
        apellido= request.form['apellido']
        username= request.form['username']
        password= request.form['password']
        fotografia= request.files['fotografia']
        id_rol= request.form['id_rol']
        tiempo= datetime.now()
        hora_actual= tiempo.strftime('%Y%H%M%S')
        if fotografia.filename!= '':
            nombre_foto= hora_actual+"_"+fotografia.filename
            fotografia.save(os.path.join('static/fotos_usuarios', nombre_foto))
            sql= "INSERT INTO usuarios (nombre, apellido, username, password, imagen, id_rol) VALUES (%s, %s, %s, %s, %s, %s)"
            datos= (nombre, apellido, username, password, nombre_foto, id_rol)
            conexion= mysql.connection
            cursor= conexion.cursor()
            cursor.execute(sql, datos)
            conexion.commit()
            return redirect(url_for('usuarios_administrador'))

# ruta para iniciar sesión en la applicación web
@app.route('/login', methods=['POST'])
def login():    
    if request.method== 'POST':
        username=request.form['username']
        password=request.form['password']
        conexion=mysql.connection
        cursor=conexion.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE username=%s AND password=%s",(username,password))
        dato= cursor.fetchone()
        conexion.commit()
        if dato:
            session["logueado"]= True
            session["id"]= dato[0]
            session["nombre"]= dato[1]
            session["apellido"]= dato[2]
            session["username"]= dato[3]
            session["imagen"]= dato[5]
            if dato[6] == 1:
                session["id_rol"] = 'ADMIN'
            elif dato[6] == 2:
                session["id_rol"] = 'USER'
            if session["id_rol"] == 'ADMIN':
                return render_template('administrador/index_administrador.html')
            elif session["id_rol"] == 'USER':
                return render_template('usuarios/index_usuarios.html')             
        else:
            return redirect(url_for('index'))

# ruta para eliminar un registro de la base de datos
@app.route('/borrar_usuario/<string:id>')
@admin_required
def borrar_permiso_carro(id):
     if "username" in session:
        conexion = mysql.connection
        cursor = conexion.cursor()
        cursor.execute('SELECT imagen FROM usuarios WHERE id=%s',[id])
        usuario= cursor.fetchone()
        conexion.commit()
        print(usuario)

        if os.path.exists("static/fotos_usuarios/"+str(usuario[0])):
            os.unlink("static/fotos_usuarios/"+str(usuario[0]))

        conexion = mysql.connection
        cursor = conexion.cursor()
        cursor.execute('DELETE FROM usuarios WHERE id=%s',[id])
        conexion.commit()
        return redirect(url_for('usuarios_administrador'))
     
# logica para calcular el precio a pagar por el servicio de parqueadero
@app.route("/calcular/<id>", methods=["POST"])
def calcular(id):
   if "username" in session:
    placa= request.form["placa"]
    hora_ingreso = request.form["hora_ingreso"]
    hora_salida = request.form["hora_salida"]
    precio= request.form["precio"]
    horas_cobradas= request.form["horas_cobradas"]
    detalle= request.form=["detalle"]

    # Convertir a objetos datetime
    ingreso_dt = datetime.fromisoformat(hora_ingreso)
    salida_dt = datetime.fromisoformat(hora_salida)

    # Validar que la hora de salida sea mayor a la hora de ingreso
    if salida_dt <= ingreso_dt:
        return render_template('resultado.html',
                               tiempo_real="0.00",
                               horas_cobradas=0,
                               precio=0,
                               detalle="❌ Error: La hora de salida debe ser mayor a la hora de ingreso",
                               hora_ingreso=hora_ingreso,
                               hora_salida=hora_salida)

    # Calcular diferencia en horas (decimales)
    diferencia = salida_dt - ingreso_dt
    horas = diferencia.total_seconds() / 3600.0

    # Convertir a string con el formato deseado
    ingreso_str = ingreso_dt.strftime('%Y%H%M%S')
    salida_str = salida_dt.strftime('%Y%H%M%S')
    print(ingreso_str, salida_str)

    # Lógica: mínimo 1 hora; si >1h prorrateo exacto
    if horas <= 0:
        precio = 0
        horas_cobradas = 0
        detalle = "Horas inválidas"
    else:
        if horas < MIN_HORAS:
            horas_cobradas = MIN_HORAS
            precio = int(round(MIN_HORAS * TARIFA_POR_HORA))
            detalle = f"Cobro mínimo de {MIN_HORAS}h por ${precio}"
        else:
            horas_cobradas = round(horas, 2)  # mostrar con 2 decimales
            precio = int(round(horas * TARIFA_POR_HORA))
            detalle = f"Cobro promediado por {horas_cobradas}h a ${TARIFA_POR_HORA}/h"

    sql = "UPDATE registros SET placa=%s, hora_ingreso=%s, hora_salida=%s, precio=%s, horas_cobradas=%s, detalle=%s WHERE id=%s "
    datos = (placa, hora_ingreso, hora_salida, precio, horas_cobradas, detalle, id)
    # Guardar en la base de datos
    conexion = mysql.connection
    cursor = conexion.cursor()
    cursor.execute(sql, datos)
    conexion.commit()
    # Actualizar estado del parqueo al salir un vehículo
    estado = procesar_salida_de_parqueo()
    print(estado)
    # Renderizar resultado en plantilla
    return render_template('resultado.html',
                           tiempo_real=f"{horas:.2f}",
                           horas_cobradas=horas_cobradas,
                           precio=precio,
                           detalle=detalle,
                           hora_ingreso=hora_ingreso,
                           hora_salida=hora_salida)

# script para llamar los valores que se necesitan
@app.route('/editar/<id>')
def editar(id):
   if "username" in session:
    conexion= mysql.connection
    cursor= conexion.cursor()
    cursor.execute("SELECT * FROM registros WHERE id=%s",[id])
    carro= cursor.fetchall()
    conexion.commit()
    return render_template('usuarios/precio_final.html', dato=carro)

# endpoint para ver los vehiculos ingresados a la app web, aqui se podra ingresar la hora final y cobrar
@app.route('/vehiculos')
def vehiculos():
   if "username" in session:
    conexion= mysql.connection
    cursor= conexion.cursor()
    cursor.execute("SELECT * FROM registros")
    dato= cursor.fetchall()
    conexion.commit()
    return render_template('usuarios/vehiculos.html', datos=dato)

# API para filtrar datos de la app web por placa (búsqueda en tiempo real)
@app.route('/buscar_placa', methods=["GET"])
def buscar_placa():
   if "username" in session:
    q = request.args.get('q', '')
    conexion = mysql.connection
    cursor = conexion.cursor()
    like = f"%{q}%"
    cursor.execute("SELECT id, placa, hora_ingreso, hora_salida, precio, horas_cobradas, detalle, caja FROM registros WHERE placa LIKE %s AND detalle IS NOT NULL LIMIT 100", (like,))
    rows = cursor.fetchall()
    conexion.commit()
    datos = []
    for row in rows:
        datos.append({
            "id": row[0],
            "placa": row[1],
            "hora_ingreso": datetimeformat(row[2]),
            "hora_salida": datetimeformat(row[3]),
            "precio": row[4],
            "horas_cobradas": row[5],
            "detalle": row[6],
            "caja": row[7]
        })
    return jsonify({"datos": datos})

# Alias para compatibilidad con la ruta antigua (acepta GET/POST)
@app.route('/busar_placa', methods=["GET", "POST"])
def busar_placa_alias():
   if "username" in session:
    return buscar_placa()

# paginacion de los datos de los vehiculos ingresados al parqueadero para el dashboard del administrador, se muestra 9 registros por pagina y se puede navegar entre paginas
@app.route('/vehiculos_admin')
def vehiculos_admin():
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page
    
# conexión a la base de datos y consulta con paginación
    conexion = mysql.connection
    cursor = conexion.cursor()
    cursor.execute("SELECT id, placa, hora_ingreso, hora_salida, precio, horas_cobradas, detalle, caja FROM registros WHERE detalle IS NOT NULL LIMIT %s OFFSET %s", (per_page, offset))
    rows = cursor.fetchall()

    # Contar total de registros
    cursor.execute("SELECT COUNT(*) FROM registros WHERE detalle IS NOT NULL")
    total = cursor.fetchone()[0]

    total_pages = (total // per_page) + (1 if total % per_page else 0)

    return render_template('administrador/vehiculos_admin.html',
                           usuarios=rows,
                           page=page,
                           total_pages=total_pages)

# endpoint para ingresar al template dashboard.html, de la app web 
@app.route('/dashboard')
def dashboard():
   if "username" in session:
    return redirect(url_for('estado_parqueo'))

#script para ingresar datos a la app web para despues calcular el precio del servicio
@app.route('/agree', methods=['POST'])
def agree():
   if "username" in session:
    placa= request.form["placa"]
    hora_ingreso= request.form["hora_ingreso"]
    username = session['username']  # obtener el nombre de usuario de la sesión
    conexion= mysql.connection
    cursor= conexion.cursor()
    cursor.execute("INSERT INTO registros(placa, hora_ingreso, caja) VALUES (%s,%s,%s)",(placa, hora_ingreso, username))
    conexion.commit()
    estado= procesar_ingreso_en_parqueo()  # actualizar el estado del parqueo al ingresar un vehículo
    print(estado)
    return redirect(url_for('dashboard'))

# endpoint de la aplicación para editar un usuario de la base de datos
@app.route('/editar_usuario/<id>')
@admin_required
def editar_usuario(id):
   if "username" in session:
    conexion= mysql.connection
    cursor= conexion.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE id=%s",[id])
    usuario= cursor.fetchall()
    conexion.commit()
    return render_template('administrador/editar_usuario.html', usuario=usuario)

# endpoint para actualizar los datos editados del usuario en la base de datos
@app.route('/actualizar_usuario/<id>', methods=['POST'])
@admin_required
def actualizar_usuario(id):
   if "username" in session:
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        username = request.form['username']
        password = request.form['password']
        fotografia = request.files.get('fotografia')
        id_rol = request.form['id_rol']
        tiempo = datetime.now()
        hora_actual = tiempo.strftime('%Y%H%M%S')

        # obtener la imagen actual de la BD
        conexion = mysql.connection
        cursor = conexion.cursor()
        cursor.execute('SELECT imagen FROM usuarios WHERE id=%s', [id])
        fila = cursor.fetchone()
        conexion.commit()
        imagen_actual = fila[0] if fila else None

        imagen_db = imagen_actual

        # si se sube una nueva foto, guardarla y eliminar la anterior
        if fotografia and fotografia.filename != '':
            nombre_foto = hora_actual + "_" + fotografia.filename
            fotografia.save(os.path.join('static', 'fotos_usuarios', nombre_foto))
            # eliminar la foto anterior si existe
            if imagen_actual and os.path.exists(os.path.join('static', 'fotos_usuarios', str(imagen_actual))):
                os.unlink(os.path.join('static', 'fotos_usuarios', str(imagen_actual)))
            imagen_db = nombre_foto

        # actualizar los datos en la BD (usar la imagen correspondiente)
        sql = "UPDATE usuarios SET nombre=%s, apellido=%s, username=%s, password=%s, imagen=%s, id_rol=%s WHERE id=%s"
        datos = (nombre, apellido, username, password, imagen_db, id_rol, id)
        conexion = mysql.connection
        cursor = conexion.cursor()
        cursor.execute(sql, datos)
        conexion.commit()
        return redirect(url_for('usuarios_administrador'))
    
# carnet para los usuarios de la app web
@app.route('/carnet_usuario/<id>')
@admin_required
def carnet_usuario(id):
    if "username" in session:
     conexion= mysql.connection
     cursor= conexion.cursor()
     cursor.execute("SELECT * FROM usuarios WHERE id=%s",[id])
     dato= cursor.fetchall()
     conexion.commit()
     return render_template('administrador/carnet_trabajadores.html', usuario=dato)
    
# api para contar el dinero en caja por usuario de la app web
@app.route('/caja_usuario', methods=["GET"])
def caja_usuario():
   if "username" in session:
    conexion = mysql.connection
    cursor = conexion.cursor()
    cursor.execute("SELECT DATE_FORMAT(hora_ingreso, '%M') AS mes, COUNT(*) AS total FROM registros GROUP BY mes, MONTH(hora_ingreso) ORDER BY MONTH(hora_ingreso) ASC;")
    resultados = cursor.fetchall()
    conexion.commit()
    return jsonify({"resultados": resultados})

# enpoint para ver los graficos de la app web smart parking
@app.route('/dashboard_graficos')
def dashboard_graficos():
   if "username" in session:
    return redirect(url_for('estado_parqueo_admin'))

# api para obtner el dinero total en caja por mes para el dashboard de la app web
@app.route('/caja_mensual', methods=["GET"])
def caja_mensual():
    if "username" in session:
        conexion = mysql.connection
        cursor = conexion.cursor()
        cursor.execute("SELECT DATE_FORMAT(hora_salida, '%M') AS mes, SUM(precio) AS total FROM registros GROUP BY mes, MONTH(hora_salida) ORDER BY MONTH(hora_salida) ASC;")
        caja_mensual = cursor.fetchall()
        conexion.commit()
    return jsonify({"caja_mensual": caja_mensual})

# de aqui en adelante logica para el contador de puestos disponibles en el parqueadero, se asume que el parqueadero tiene una capacidad de 100 puestos.
# Función para obtener el estado actual del parqueo desde la base de datos
def get_estado():
   if "username" in session:
    cur = mysql.connection.cursor()
    cur.execute("SELECT puestos_disponibles FROM parqueo_estado WHERE id = 1")
    estado = cur.fetchone()
    cur.close()
    if estado is None:
        raise ValueError("No se encontró el estado del parqueo en la BD")
    return estado[0]

# funcion para procesar la salida de un vehiculo del parqueo
def procesar_salida_de_parqueo():
   if "username" in session:
    cur = mysql.connection.cursor()
    cur.execute("SELECT puestos_disponibles FROM parqueo_estado WHERE id = 1")
    estado = cur.fetchone()
    if estado is None:
        cur.close()
        raise ValueError("No se encontró el estado del parqueo en la BD")

    puestos_disponibles = estado[0]
    if puestos_disponibles < MAX_PUESTOS:
        nuevos_puestos = puestos_disponibles + 1
        cur.execute("UPDATE parqueo_estado SET puestos_disponibles = %s WHERE id = 1", (nuevos_puestos,))
        mysql.connection.commit()
        puestos_disponibles = nuevos_puestos

    puestos_ocupados = MAX_PUESTOS - puestos_disponibles
    cur.close()
    return {'disponibles': puestos_disponibles, 'ocupados': puestos_ocupados}

# Función para procesar el ingreso de un vehículo al parqueo
def procesar_ingreso_en_parqueo():
   if "username" in session:
    cur = mysql.connection.cursor()
    cur.execute("SELECT puestos_disponibles FROM parqueo_estado WHERE id = 1")
    estado = cur.fetchone()
    if estado is None:
        cur.close()
        raise ValueError("No se encontró el estado del parqueo en la BD")

    puestos_disponibles = estado[0]
    if puestos_disponibles > 0:
        nuevos_puestos = puestos_disponibles - 1
        cur.execute("UPDATE parqueo_estado SET puestos_disponibles = %s WHERE id = 1", (nuevos_puestos,))
        mysql.connection.commit()
        puestos_disponibles = nuevos_puestos

    puestos_ocupados = MAX_PUESTOS - puestos_disponibles
    cur.close()
    return {'disponibles': puestos_disponibles, 'ocupados': puestos_ocupados}

# Ruta para mostrar el estado del parqueo
@app.route('/estado_parqueo')
def estado_parqueo():
   if "username" in session:
    puestos_disponibles = get_estado()
    puestos_ocupados = MAX_PUESTOS - puestos_disponibles
    return render_template("usuarios/dashboard.html",
                           disponibles=puestos_disponibles,
                           ocupados=puestos_ocupados,
                           max_puestos=MAX_PUESTOS)

# Ruta para procesar la salida de un vehículo y actualizar el estado del parqueo
@app.route('/parqueo/salir')
def salir_parqueo():
   if "username" in session:
    estado = procesar_salida_de_parqueo()
    return render_template("salir.html",
                          disponibles=estado['disponibles'],
                          ocupados=estado['ocupados'],
                          max_puestos=MAX_PUESTOS)

# ruta para filtrar los registro por valor not null de la columna detalle de la base datos y mostrar el resultado en la app web
@app.route('/filtrar_detalle')
def filtrar_detalle():
   if "username" in session:
    conexion = mysql.connection
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM registros WHERE detalle IS NULL")
    dato = cursor.fetchall()
    conexion.commit()
    return render_template('/usuarios/vehiculos.html', datos=dato)

# contador de puestos disponibles para el dashboard del administrador, se muestra el numero de puestos disponibles y ocupados en tiempo real
@app.route('/estado_parqueo_admin')
@admin_required
def estado_parqueo_admin():
   if "username" in session:
    puestos_disponibles = get_estado()
    puestos_ocupados = MAX_PUESTOS - puestos_disponibles
    return render_template("administrador/dashboard.html",
                           disponibles=puestos_disponibles,
                           ocupados=puestos_ocupados,
                           max_puestos=MAX_PUESTOS)

# API para filtrar datos de la app web por placa (búsqueda en tiempo real)
@app.route('/buscar_placa_usuarios', methods=["GET"])
def buscar_placa_usuarios():
   if "username" in session:
    q = request.args.get('q', '')
    conexion = mysql.connection
    cursor = conexion.cursor()
    like = f"%{q}%"
    cursor.execute("SELECT id, placa, hora_ingreso, hora_salida, precio, horas_cobradas, detalle, caja FROM registros WHERE placa LIKE %s AND detalle IS NULL LIMIT 100", (like,))
    rows = cursor.fetchall()
    conexion.commit()
    datos = []
    for row in rows:
        datos.append({
            "id": row[0],
            "placa": row[1],
            "hora_ingreso": datetimeformat(row[2]),
            "hora_salida": datetimeformat(row[3]),
            "precio": row[4],
            "horas_cobradas": row[5],
            "detalle": row[6],
            "caja": row[7]
        })
    return jsonify({"datos": datos})

# paginacion y filtro de los datos de los vehiculos ingresados al parqueadero para el dashboard del administrador, se muestra 9 registros por pagina y se puede navegar entre paginas
@app.route('/filtrar_detalle_admin')
def filtrar_detalle_admin():
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page

    # conexión a la base de datos y consulta con paginación y filtro
    conexion = mysql.connection
    cursor = conexion.cursor()
    cursor.execute("SELECT id, placa, hora_ingreso, hora_salida, precio, horas_cobradas, detalle, caja FROM registros WHERE detalle IS NULL LIMIT %s OFFSET %s", (per_page, offset))
    rows = cursor.fetchall()

    # Contar total de registros filtrados
    cursor.execute("SELECT COUNT(*) FROM registros WHERE detalle IS NULL")
    total = cursor.fetchone()[0]

    total_pages = (total // per_page) + (1 if total % per_page else 0)

    return render_template('administrador/vehiculos_admin.html',
                           usuarios=rows,
                           page=page,
                           total_pages=total_pages)


# endpoint donde visualizamos haciendo una consulta a la base datos, cunatos carros estan estan son salir y sus datos 
@app.route('/vehiculos_sin_salir')
@admin_required
def vehiculos_sin_salir():
   if "username" in session:
    conexion = mysql.connection
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM registros WHERE detalle IS NULL")
    salida = cursor.fetchall()
    conexion.commit()
    return render_template('/administrador/salida.html', datos=salida)
   
# API para filtrar datos de la app web por placa (búsqueda en tiempo real)
@app.route('/buscar_placa_salida', methods=["GET"])
def buscar_placa_salida():
   if "username" in session:
    q = request.args.get('q', '')
    conexion = mysql.connection
    cursor = conexion.cursor()
    like = f"%{q}%"
    cursor.execute("SELECT id, placa, hora_ingreso, hora_salida, precio, horas_cobradas, detalle, caja FROM registros WHERE placa LIKE %s AND detalle IS NULL LIMIT 100", (like,))
    rows = cursor.fetchall()
    conexion.commit()
    datos = []
    for row in rows:
        datos.append({
            "id": row[0],
            "placa": row[1],
            "hora_ingreso": datetimeformat(row[2]),
            "hora_salida": datetimeformat(row[3]),
            "precio": row[4],
            "horas_cobradas": row[5],
            "detalle": row[6],
            "caja": row[7]
        })
    return jsonify({"datos": datos})

























if __name__ == '__main__':app.run(debug=True)