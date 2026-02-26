from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
from datetime import datetime
import database
import re
import pdfkit
import mysql.connector
from database import get_connection


app = Flask(__name__)
app.secret_key = 'clave_secreta_segura' 

USUARIO = {"usuario": "admin", "clave": "1234"}

path_wkhtmltopdf = r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe' 
config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)

# --- RUTAS PRINCIPALES ---

@app.route('/')
def home():
    if 'usuario' in session:
        # Redirige según rol
        if session.get('rol') == 1:
            return redirect(url_for('menu_admin'))
        elif session.get('rol') == 3:
            return redirect(url_for('menu_cliente'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario_form = request.form['usuario']
        clave_form = request.form['clave']

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM usuario WHERE usuario = %s
        """, (usuario_form,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if not user:
            flash("El usuario no existe.", "danger")
            return redirect(url_for('login'))

        if user['clave'] != clave_form:
            flash("Contraseña incorrecta.", "danger")
            return redirect(url_for('login'))

        # Login correcto
        session['usuario'] = user['usuario']
        session['rol'] = user['id_rol']
        session['id_usuario'] = user['id_usuario']

        flash("Inicio de sesión exitoso.", "success")

        # Redirección por rol
        if user['id_rol'] == 1:
            return redirect(url_for('menu_admin'))
        elif user['id_rol'] == 3:
            return redirect(url_for('menu_cliente'))

        return redirect(url_for('menu_general'))

    return render_template('login.html')


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        cedula = request.form.get('cedula', '').strip()
        carnet = request.form.get('carnet', '').strip()
        usuario = request.form.get('usuario', '').strip()
        email = request.form.get('email', '').strip()
        clave = request.form.get('clave', '').strip()
        
    # --- Valores automáticos ---
        tipo_usuario = "Estudiante"      # Siempre Cliente
        tipo_persona = "Física"       # Siempre Física
        id_rol = 3                    # Rol predefinido (Cliente)
        estado = "Activo"             # Estado inicial

        errores = []

        # Validaciones
        if not nombre:
            errores.append("El nombre es obligatorio.")
        if not cedula:
            errores.append("La cédula es obligatoria.")
        if not carnet:
            errores.append("El carnet es obligatorio.")
        if not usuario:
            errores.append("El usuario es obligatorio.")
        if not clave:
            errores.append("La contraseña es obligatoria.")
        if not email:
            errores.append("El correo electrónico es obligatorio.")

        if errores:
            for e in errores:
                flash(e, "danger")
            return redirect(url_for('registro'))

        # Insertar en BD
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO usuario (
                    nombre, cedula, numero_carnet, tipo_usuario,
                    tipo_persona, estado, usuario, clave, email, id_rol
                )
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                nombre, cedula, carnet, tipo_usuario,
                tipo_persona, estado, usuario, clave, email, id_rol
            ))

            conn.commit()
            flash("Usuario registrado exitosamente.", "success")

        except Exception as e:
            flash(f"Error: {e}", "danger")

        finally:
            cursor.close()
            conn.close()

        return redirect(url_for('login'))

    return render_template('registro.html')

@app.route('/admin/menu')
def menu_admin():
    if session.get('rol') != 1:
        flash("Acceso denegado.", "danger")
        return redirect(url_for('login'))
    return render_template('menu_admin.html', usuario=session['usuario'])

@app.route('/cliente/menu')
def menu_cliente():
    if session.get('rol') != 3:
        flash("Acceso denegado.", "danger")
        return redirect(url_for('login'))
    
    id_usuario = session.get('id_usuario')
    usuario = session.get('usuario')
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Contar préstamos activos del usuario
    cursor.execute("""
        SELECT COUNT(*) as total 
        FROM renta_devolucion 
        WHERE id_usuario = %s 
        AND fecha_devolucion IS NULL
    """, (id_usuario,))
    prestamos_activos = cursor.fetchall()[0]['total']
    
    # Contar equipos disponibles
    cursor.execute("""
        SELECT COUNT(*) as total 
        FROM equipo 
        WHERE estado = 'Disponible'
    """)
    equipos_disponibles = cursor.fetchall()[0]['total']
    
    # Obtener préstamos activos con detalles
    cursor.execute("""
        SELECT r.*, 
            e.descripcion AS equipo_nombre, 
            e.numero_serial AS numero_serial
        FROM renta_devolucion r
        JOIN equipo e ON r.id_equipo = e.id_equipo
        WHERE r.id_usuario = %s 
        AND r.fecha_devolucion IS NULL
        ORDER BY r.fecha_prestamo DESC
    """, (id_usuario,))
    prestamos = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    # Determinar estado de cuenta
    estado_cuenta = "Al día" if prestamos_activos == 0 else "Activo"
    
    return render_template('menu_cliente.html', 
                        usuario=usuario,
                        prestamos_activos=prestamos_activos,
                        equipos_disponibles=equipos_disponibles,
                        estado_cuenta=estado_cuenta,
                        prestamos=prestamos)

@app.route('/menu')
def menu_general():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    return render_template('menu.html', usuario=session['usuario'])


@app.route('/logout')
def logout():
    session.pop('usuario', None)
    return redirect(url_for('login'))

@app.route('/cliente/equipos_disponibles')
def equipos_disponibles_cliente():
    if session.get('rol') != 3:
        return redirect(url_for('login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM equipo 
        WHERE estado = 'Disponible'
        ORDER BY id_equipo DESC
    """)
    
    equipos = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('cliente_equipos_disponibles.html', equipos=equipos)
@app.route('/cliente/solicitar_prestamo/<int:id_equipo>', methods=['POST'])
def solicitar_prestamo(id_equipo):
    if session.get('rol') != 3:
        return redirect(url_for('login'))

    id_usuario = session.get('id_usuario')  # Debes guardar id en sesión al hacer login
    id_empleado = 1  # Admin asignado; luego se podrá escoger automáticamente

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Insertar préstamo
        cursor.execute("""
            INSERT INTO renta_devolucion
            (id_empleado, id_equipo, id_usuario, fecha_prestamo, estado)
            VALUES (%s, %s, %s, NOW(), 'Prestado')
        """, (id_empleado, id_equipo, id_usuario))

        cursor.execute("""
            UPDATE equipo SET estado = 'Prestado'
            WHERE id_equipo = %s
        """, (id_equipo,))

        conn.commit()
        flash("Préstamo registrado exitosamente.", "success")

        conn.commit()
        flash("Préstamo registrado exitosamente.", "success")
    
    except Exception as e:
        flash(f"Error: {e}", "danger")

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('menu_cliente'))

@app.route('/cliente/mis_prestamos')
def mis_prestamos():
    if session.get('rol') != 3:
        return redirect(url_for('login'))

    id_usuario = session.get('id_usuario')

    if not id_usuario:
        flash("Error: sesión expirada o usuario no identificado.", "danger")
        return redirect(url_for('login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
    SELECT r.*, e.descripcion AS equipo_nombre
    FROM renta_devolucion r
    JOIN equipo e ON r.id_equipo = e.id_equipo
    WHERE r.id_usuario = %s AND r.estado = 'Prestado'
""", (id_usuario,))

    prestamos = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('cliente_mis_prestamos.html', prestamos=prestamos)
@app.route('/cliente/devolver_equipo/<int:id_prestamo>', methods=['POST'])
def devolver_equipo(id_prestamo):
    if session.get('rol') != 3:
        return redirect(url_for('login'))

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1. Obtener equipo asociado
        cursor.execute("""
            SELECT id_equipo FROM renta_devolucion 
            WHERE id_prestamo = %s
        """, (id_prestamo,))
        result = cursor.fetchone()

        if not result:
            flash("Préstamo no encontrado.", "danger")
            return redirect(url_for('mis_prestamos'))

        id_equipo = result[0]

        # 2. Actualizar devolución
        cursor.execute("""
            UPDATE renta_devolucion
            SET fecha_devolucion = NOW(), estado = 'Devuelto'
            WHERE id_prestamo = %s
        """, (id_prestamo,))

        # 3. Cambiar estado del equipo
        cursor.execute("""
            UPDATE equipo SET estado = 'Disponible'
            WHERE id_equipo = %s
        """, (id_equipo,))

        conn.commit()
        flash("Equipo devuelto correctamente.", "success")

    except Exception as e:
        flash(f"Error al devolver: {e}", "danger")

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('mis_prestamos'))
@app.route('/cliente/historial_prestamos')
def historial_prestamos():
    if session.get('rol') != 3:
        return redirect(url_for('login'))

    id_usuario = session.get('id_usuario')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.*, 
            e.descripcion AS equipo_nombre,
            e.numero_serial AS numero_serial
        FROM renta_devolucion r
        JOIN equipo e ON r.id_equipo = e.id_equipo
        WHERE r.id_usuario = %s
        ORDER BY r.fecha_prestamo DESC
    """, (id_usuario,))

    prestamos = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('cliente_historial_prestamos.html', prestamos=prestamos)

@app.route('/admin/prestamos')
def admin_prestamos():
    if session.get('rol') != 1:
        return redirect(url_for('login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.id_prestamo,
            u.nombre AS usuario,
            COALESCE(m.descripcion, e.descripcion) AS equipo,
            e.numero_serial,
            r.fecha_prestamo,
            r.fecha_devolucion,
            r.estado,
            r.comentario
        FROM renta_devolucion r
        JOIN usuario u ON r.id_usuario = u.id_usuario
        JOIN equipo e ON r.id_equipo = e.id_equipo
        LEFT JOIN modelo m ON e.id_modelo = m.id_modelo
        ORDER BY r.fecha_prestamo DESC
    """)


    prestamos = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('admin_prestamos.html', prestamos=prestamos)

# --- CRUD 1: GESTIÓN DE MARCAS (/marcas) ---

@app.route('/marcas', methods=['GET', 'POST'])
def crud_marcas():

    if 'usuario' not in session: return redirect(url_for('login'))

    if request.method == 'POST':
        descripcion = request.form.get('descripcion', '').strip()
        estado = request.form.get('estado')
        
        errores = []

        if not descripcion:
            errores.append("La descripción de la marca es obligatoria.")
        elif len(descripcion) > 100:
            errores.append("La descripción no puede exceder los 100 caracteres.")
            
        if estado not in ['Activo', 'Inactivo']:
            errores.append("El estado seleccionado no es válido.")
            
        
        if errores:
            for error in errores:
                flash(error, 'danger')
        else:
         
            exito, mensaje = database.insertar_marca(descripcion, estado)
            flash(mensaje, 'success' if exito else 'danger')

        return redirect(url_for('crud_marcas'))


    marcas = database.get_marcas()
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    descripcion = request.args.get('descripcion', '').strip()
    estado = request.args.get('estado', '')

# Construir consulta con ambos filtros
    conditions = []
    params = []

    if descripcion:
        conditions.append("descripcion LIKE %s")
        params.append('%' + descripcion + '%')

    if estado:
        conditions.append("estado = %s")
        params.append(estado)

# Armar la consulta SQL
    if conditions:
        sql = "SELECT * FROM marca WHERE " + " AND ".join(conditions)
        cursor.execute(sql, params)
    else:
        sql = "SELECT * FROM marca"
        cursor.execute(sql)

    marcas = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('marcas.html', marcas=marcas)

@app.route('/borrar_marca/<int:id_marca>', methods=['GET'])
def borrar_marca(id_marca):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM marca WHERE id_marca=%s", (id_marca,))
    conn.commit()
    cursor.close()
    conn.close()
    return "<script>alert('Marca eliminada');window.location='/marcas';</script>"





@app.route('/marcas/actualizar/<int:id_marca>', methods=['POST'])
def actualizar_marca(id_marca):
    if 'usuario' not in session: return redirect(url_for('login'))
    
    descripcion = request.form.get('descripcion', '').strip()
    estado = request.form.get('estado')
    
    errores = []
    
    if not descripcion:
        errores.append("La descripción de la marca es obligatoria.")
    elif len(descripcion) > 100:
        errores.append("La descripción no puede exceder los 100 caracteres.")
        

    if estado not in ['Activo', 'Inactivo']:
        errores.append("El estado seleccionado no es válido.")
        
    if errores:
        for error in errores:
            flash(error, 'danger')

        return redirect(url_for('crud_marcas'))


    exito, mensaje = database.actualizar_marca(id_marca, descripcion, estado)
    flash(mensaje, 'success' if exito else 'danger')
    
    return redirect(url_for('crud_marcas'))



# --- CRUD 2: GESTIÓN DE TIPO DE EQUIPO (/tipo_equipo) ---

@app.route('/tipo_equipo', methods=['GET', 'POST'])
def crud_tipo_equipo():
    if 'usuario' not in session: return redirect(url_for('login'))

    if request.method == 'POST':
        descripcion = request.form.get('descripcion', '').strip()
        estado = request.form.get('estado')
        
        errores = []
        if not descripcion:
            errores.append("La descripción del Tipo de Equipo es obligatoria.")
        elif len(descripcion) > 100:
            errores.append("La descripción no puede exceder los 100 caracteres.")
            
       
        if estado not in ['Activo', 'Inactivo']:
            errores.append("El estado seleccionado no es válido.")
            
        
        if errores:
            for error in errores:
                flash(error, 'danger')
        else:
         
            exito, mensaje = database.insertar_tipo_equipo(descripcion, estado)
            flash(mensaje, 'success' if exito else 'danger')

        return redirect(url_for('crud_tipo_equipo'))

    tipo_equipo = database.get_tipos_equipo()
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    descripcion = request.args.get('descripcion', '')
    estado = request.args.get('estado', '')

# Construir consulta con ambos filtros
    conditions = []
    params = []

    if descripcion:
        conditions.append("descripcion LIKE %s")
        params.append('%' + descripcion + '%')

    if estado:
        conditions.append("estado = %s")
        params.append(estado)

# Armar la consulta SQL
    if conditions:
        sql = "SELECT * FROM tipo_equipo WHERE " + " AND ".join(conditions)
        cursor.execute(sql, params)
    else:
        sql = "SELECT * FROM tipo_equipo"
        cursor.execute(sql)

    tipos = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('tipo_equipo.html', tipos=tipos)


@app.route('/borrar_tipo_equipo/<int:id_tipo_equipo>', methods=['POST'])
def borrar_tipo_equipo(id_tipo_equipo):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM equipo WHERE id_equipo = %s", (id_equipo,))
        conn.commit()
        flash('Equipo eliminado con éxito', 'success')
    except Exception as e:
        flash(f'Error al eliminar el equipo: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('crud_equipos'))
#

@app.route('/tipo_equipo/actualizar/<int:id_tipo_equipo>', methods=['POST'])
def actualizar_tipo_equipo(id_tipo_equipo):
    if 'usuario' not in session: return redirect(url_for('login'))
    
    descripcion = request.form.get('descripcion', '').strip()
    estado = request.form.get('estado')
    
    errores = []
    
    if not descripcion:
        errores.append("La descripción del Tipo de Equipo es obligatoria.")
    elif len(descripcion) > 100:
        errores.append("La descripción no puede exceder los 100 caracteres.")
        
    if estado not in ['Activo', 'Inactivo']:
        errores.append("El estado seleccionado no es válido.")
        
    if errores:
        for error in errores:
            flash(error, 'danger')
        return redirect(url_for('crud_tipo_equipo'))

    exito, mensaje = database.actualizar_tipo_equipo(id_tipo_equipo, descripcion, estado)
    flash(mensaje, 'success' if exito else 'danger')
    
    return redirect(url_for('crud_tipo_equipo'))



# CRUD 3 TECNOLOGIA #####
@app.route('/tecnologias', methods=['GET', 'POST'])
def crud_tecnologias():
    if 'usuario' not in session: return redirect(url_for('login'))

    if request.method == 'POST':
        descripcion = request.form.get('descripcion', '').strip()
        estado = request.form.get('estado')
        
        errores = []

        if not descripcion:
            errores.append("La descripción de la Tecnología es obligatoria.")
        elif len(descripcion) > 100:
            errores.append("La descripción no puede exceder los 100 caracteres.")
            
        if estado not in ['Activo', 'Inactivo']:
            errores.append("El estado seleccionado no es válido.")
            
        
        if errores:
            for error in errores:
                flash(error, 'danger')
        else:
            exito, mensaje = database.insertar_tecnologia(descripcion, estado)
            flash(mensaje, 'success' if exito else 'danger')

        return redirect(url_for('crud_tecnologias'))

    tecnologias = database.get_tecnologias()

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # --- AGREGAR NUEVA TECNOLOGÍA ---
    if request.method == 'POST':
        descripcion = request.form['descripcion']
        estado = request.form['estado']
        cursor.execute("""
            INSERT INTO tecnologia_conexion (descripcion, estado)
            VALUES (%s, %s)
        """, (descripcion, estado))
        conn.commit()
        flash('Tecnología agregada con éxito.', 'success')
        cursor.close()
        conn.close()
        return redirect(url_for('crud_tecnologias'))

    # --- BÚSQUEDA / FILTRO ---
    query = "SELECT * FROM tecnologia_conexion WHERE 1=1"
    params = []

    descripcion = request.args.get('descripcion', '')
    estado = request.args.get('estado', '')

    if descripcion:
        query += " AND descripcion LIKE %s"
        params.append(f"%{descripcion}%")
    if estado:
        query += " AND estado = %s"
        params.append(estado)

    cursor.execute(query, params)
    tecnologias = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('tecnologias.html', tecnologias=tecnologias)

@app.route('/borrar_tecnologia/<int:id_tecnologia>', methods=['POST'])
def borrar_tecnologia(id_tecnologia):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tecnologia_conexion WHERE id_tecnologia = %s", (id_tecnologia,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Tecnología eliminada correctamente.', 'success')
    return redirect(url_for('crud_tecnologias'))
#
@app.route('/tecnologias/actualizar/<int:id_tecnologia>', methods=['POST'])
def actualizar_tecnologia(id_tecnologia):
    if 'usuario' not in session: return redirect(url_for('login'))
    
    descripcion = request.form.get('descripcion', '').strip()
    estado = request.form.get('estado')
    
    errores = []
    
    if not descripcion:
        errores.append("La descripción de la Tecnología es obligatoria.")
    elif len(descripcion) > 100:
        errores.append("La descripción no puede exceder los 100 caracteres.")
        
    if estado not in ['Activo', 'Inactivo']:
        errores.append("El estado seleccionado no es válido.")
        
    if errores:
        for error in errores:
            flash(error, 'danger')
        return redirect(url_for('crud_tecnologias'))

    exito, mensaje = database.actualizar_tecnologia(id_tecnologia, descripcion, estado)
    flash(mensaje, 'success' if exito else 'danger')
    
    return redirect(url_for('crud_tecnologias'))




#### CRUD 4 MODELOS ####

@app.route('/modelos', methods=['GET', 'POST'])
def crud_modelos():
    if 'usuario' not in session: return redirect(url_for('login'))

    marcas = database.get_marcas()
    ids_marcas_validas = {str(m['id_marca']) for m in marcas}

    if request.method == 'POST':
        id_marca = request.form.get('id_marca')
        descripcion = request.form.get('descripcion', '').strip()
        estado = request.form.get('estado')
        
        errores = []


        if id_marca not in ids_marcas_validas:
            errores.append("Debe seleccionar una Marca válida.")

        if not descripcion:
            errores.append("La descripción del Modelo es obligatoria.")
        elif len(descripcion) > 100:
            errores.append("La descripción no puede exceder los 100 caracteres.")

        if estado not in ['Activo', 'Inactivo']:
            errores.append("El estado seleccionado no es válido.")

        if errores:
            for error in errores:
                flash(error, 'danger')
        else:
            exito, mensaje = database.insertar_modelo(id_marca, descripcion, estado)
            flash(mensaje, 'success' if exito else 'danger')

        return redirect(url_for('crud_modelos'))

    modelos = database.get_modelos()
    
    marcas_map = {m['id_marca']: m['descripcion'] for m in marcas}
    
    for modelo in modelos:
        modelo['nombre_marca'] = marcas_map.get(modelo['id_marca'], 'N/A')
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    descripcion = request.args.get('descripcion', '').strip()
    estado = request.args.get('estado', '')

# Construir consulta con ambos filtros
    conditions = []
    params = []

    if descripcion:
        conditions.append("descripcion LIKE %s")
        params.append('%' + descripcion + '%')

    if estado:
        conditions.append("estado = %s")
        params.append(estado)

# Armar la consulta SQL
    if conditions:
        sql = "SELECT * FROM modelo WHERE " + " AND ".join(conditions)
        cursor.execute(sql, params)
    else:
        cursor.execute("SELECT * FROM modelo")

    modelos = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('modelos.html', modelos=modelos)


@app.route('/borrar_modelo/<int:id_modelo>', methods=['GET'])
def borrar_modelo(id_modelo):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM modelo WHERE id_modelo = %s"
        cursor.execute(sql, (id_modelo,))
        conn.commit()
        cursor.close()
        conn.close()
        return "<script>alert('Modelo eliminado con éxito');window.location='/modelos';</script>"
    except Exception as e:
        return f"Error al eliminar modelo: {e}"


#
@app.route('/modelos/actualizar/<int:id_modelo>', methods=['POST'])
def actualizar_modelo(id_modelo):
    if 'usuario' not in session: return redirect(url_for('login'))
    
    marcas = database.get_marcas()
    ids_marcas_validas = {str(m['id_marca']) for m in marcas}

    id_marca = request.form.get('id_marca')
    descripcion = request.form.get('descripcion', '').strip()
    estado = request.form.get('estado')
    
    errores = []

    if id_marca not in ids_marcas_validas:
        errores.append("Debe seleccionar una Marca válida.")
    
    if not descripcion:
        errores.append("La descripción del Modelo es obligatoria.")
    elif len(descripcion) > 100:
        errores.append("La descripción no puede exceder los 100 caracteres.")
        
    if estado not in ['Activo', 'Inactivo']:
        errores.append("El estado seleccionado no es válido.")
        
    if errores:
        for error in errores:
            flash(error, 'danger')
        return redirect(url_for('crud_modelos'))

    exito, mensaje = database.actualizar_modelo(id_modelo, id_marca, descripcion, estado)
    flash(mensaje, 'success' if exito else 'danger')
    
    return redirect(url_for('crud_modelos'))



##### CRUD 5 USUARIOS #####

@app.route('/usuarios', methods=['GET', 'POST'])
def crud_usuarios():
    if 'usuario' not in session: return redirect(url_for('login'))

    tipos_usuario = ['Estudiante', 'Profesor', 'Administrativo']
    tipos_persona = ['Física', 'Jurídica']
    estados = ['Activo', 'Inactivo']

    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        cedula = request.form.get('cedula', '').strip()
        numero_carnet = request.form.get('numero_carnet', '').strip()
        tipo_usuario = request.form.get('tipo_usuario')
        tipo_persona = request.form.get('tipo_persona')
        estado = request.form.get('estado')
        
        errores = []

        if not nombre:
            errores.append("El nombre es obligatorio.")
        elif len(nombre) > 100:
            errores.append("El nombre no puede exceder los 100 caracteres.")
            
        cedula_pattern = r'^\d{3}-\d{7}-\d{1}$'
        if not cedula:
            errores.append("La Cédula es obligatoria.")
        elif not re.match(cedula_pattern, cedula):
            errores.append("El formato de la Cédula debe ser 000-0000000-0.")

        carnet_pattern = r'^[UPAd]\d{6,19}$' # Esto lo que hace es que te deja usar U, P o A, seguido de 6 a 19 dígitos xd
        if not numero_carnet:
            errores.append("El Número de Carnet es obligatorio.")
        elif not re.match(carnet_pattern, numero_carnet):
            errores.append("El formato del Carnet no es válido. Debe empezar con U, P o A seguido de números.")
            
        if tipo_usuario not in tipos_usuario:
            errores.append("El Tipo de Usuario seleccionado no es válido.")
            
        if tipo_persona not in tipos_persona:
            errores.append("El Tipo de Persona seleccionado no es válido.")
            
        if estado not in estados:
            errores.append("El estado seleccionado no es válido.")
            
        
        if errores:
            for error in errores:
                flash(error, 'danger')
        else:
            exito, mensaje = database.insertar_usuario(nombre, cedula, numero_carnet, tipo_usuario, tipo_persona, estado)
            flash(mensaje, 'success' if exito else 'danger')

        return redirect(url_for('crud_usuarios'))

    usuarios = database.get_usuarios()
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = "SELECT * FROM usuario WHERE 1=1"
    params = []

    nombre = request.args.get('nombre', '')
    tipo_usuario = request.args.get('tipo_usuario', '')
    estado = request.args.get('estado', '')

    if nombre:
        query += " AND nombre LIKE %s"
        params.append(f"%{nombre}%")
    if tipo_usuario:
        query += " AND tipo_usuario = %s"
        params.append(tipo_usuario)
    if estado:
        query += " AND estado = %s"
        params.append(estado)

    cursor.execute(query, params)
    usuarios = cursor.fetchall()

   

    cursor.close()
    conn.close()

    return render_template(
        'usuarios.html',
        usuarios=usuarios,
        tipos_usuario=tipos_usuario,
        tipos_persona=tipos_persona
    )


@app.route('/borrar_usuario/<int:id_usuario>', methods=['POST'])
def borrar_usuario(id_usuario):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuario WHERE id_usuario = %s", (id_usuario,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Usuario eliminado correctamente.', 'success')
    return redirect(url_for('crud_usuarios'))



#
@app.route('/usuarios/actualizar/<int:id_usuario>', methods=['POST'])
def actualizar_usuario(id_usuario):
    if 'usuario' not in session: return redirect(url_for('login'))
    
    tipos_usuario = ['Estudiante', 'Profesor', 'Administrativo']
    tipos_persona = ['Física', 'Jurídica']
    estados = ['Activo', 'Inactivo']

    nombre = request.form.get('nombre', '').strip()
    cedula = request.form.get('cedula', '').strip()
    numero_carnet = request.form.get('numero_carnet', '').strip()
    tipo_usuario = request.form.get('tipo_usuario')
    tipo_persona = request.form.get('tipo_persona')
    estado = request.form.get('estado')
    
    errores = []

    if not nombre:
        errores.append("El nombre es obligatorio.")
    elif len(nombre) > 100:
        errores.append("El nombre no puede exceder los 100 caracteres.")
        
    cedula_pattern = r'^\d{3}-\d{7}-\d{1}$'
    if not cedula:
        errores.append("La Cédula es obligatoria.")
    elif not re.match(cedula_pattern, cedula):
        errores.append("El formato de la Cédula debe ser 000-0000000-0.")
        
    carnet_pattern = r'^[UPAd]\d{6,19}$'
    if not numero_carnet:
        errores.append("El Número de Carnet es obligatorio.")
    elif not re.match(carnet_pattern, numero_carnet):
        errores.append("El formato del Carnet no es válido. Debe empezar con U, P o A seguido de números.")
        
    if tipo_usuario not in tipos_usuario:
        errores.append("El Tipo de Usuario seleccionado no es válido.")
    if tipo_persona not in tipos_persona:
        errores.append("El Tipo de Persona seleccionado no es válido.")
    if estado not in estados:
        errores.append("El estado seleccionado no es válido.")
        
    if errores:
        for error in errores:
            flash(error, 'danger')
        return redirect(url_for('crud_usuarios'))

    exito, mensaje = database.actualizar_usuario(id_usuario, nombre, cedula, numero_carnet, tipo_usuario, tipo_persona, estado)
    flash(mensaje, 'success' if exito else 'danger')
    
    return redirect(url_for('crud_usuarios'))




##### CRUD 6 GESTION DE EMPLEADOS #####

@app.route('/empleados', methods=['GET', 'POST'])
def crud_empleados():
    if 'usuario' not in session: return redirect(url_for('login'))


    tandas_labor = ['Matutina', 'Vespertina', 'Nocturna']
    estados = ['Activo', 'Inactivo']

    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        cedula = request.form.get('cedula', '').strip()
        tanda_labor = request.form.get('tanda_labor')
        fecha_ingreso_str = request.form.get('fecha_ingreso')
        estado = request.form.get('estado')
        
        errores = []
        fecha_ingreso_valida = None

        if not nombre:
            errores.append("El nombre es obligatorio.")
        elif len(nombre) > 100:
            errores.append("El nombre no puede exceder los 100 caracteres.")
            
        cedula_pattern = r'^\d{3}-\d{7}-\d{1}$'
        if not cedula:
            errores.append("La Cédula es obligatoria.")
        elif not re.match(cedula_pattern, cedula):
            errores.append("El formato de la Cédula debe ser 000-0000000-0.")
            
  
        if tanda_labor not in tandas_labor:
            errores.append("La Tanda Labor seleccionada no es válida.")
            
        if not fecha_ingreso_str:
            errores.append("La Fecha de Ingreso es obligatoria.")
        else:
            try:
                fecha_ingreso_valida = datetime.strptime(fecha_ingreso_str, '%Y-%m-%d').date()
                
          
                if fecha_ingreso_valida > datetime.now().date():
                    errores.append("La Fecha de Ingreso no puede ser una fecha futura.")
            except ValueError:
                errores.append("El formato de la Fecha de Ingreso debe ser AAAA-MM-DD.")

        if estado not in estados:
            errores.append("El estado seleccionado no es válido.")
            
        
        if errores:
            for error in errores:
                flash(error, 'danger')
        else:
            exito, mensaje = database.insertar_empleado(nombre, cedula, tanda_labor, fecha_ingreso_str, estado)
            flash(mensaje, 'success' if exito else 'danger')

        return redirect(url_for('crud_empleados'))

    empleados = database.get_empleados()
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    buscar = request.args.get('buscar', '')
    tanda_labor = request.args.get('tanda_labor', '')
    fecha_ingreso = request.args.get('fecha_ingreso', '')
    estado = request.args.get('estado', '')

    query = "SELECT * FROM empleado WHERE 1=1"
    params = []

    if buscar:
        query += " AND (nombre LIKE %s OR cedula LIKE %s)"
        params.extend([f"%{buscar}%", f"%{buscar}%"])
    if tanda_labor:
        query += " AND tanda_labor = %s"
        params.append(tanda_labor)
    if fecha_ingreso:
        query += " AND fecha_ingreso = %s"
        params.append(fecha_ingreso)
    if estado:
        query += " AND estado = %s"
        params.append(estado)

    query += " ORDER BY id_empleado DESC"

    cursor.execute(query, params)
    empleados = cursor.fetchall()

    cursor.close()
    conn.close()

    tandas_labor = ['Matutina', 'Vespertina', 'Nocturna']

    return render_template('empleados.html', empleados=empleados, tandas_labor=tandas_labor)


@app.route('/borrar_empleado/<int:id_empleado>', methods=['POST'])
def borrar_empleado(id_empleado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM empleados WHERE id_empleado = %s", (id_empleado,))
        conn.commit()
        cursor.close()
        conn.close()
        flash('Empleado eliminado con éxito.', 'success')
    except Exception as e:
        flash(f'Error al eliminar el empleado: {e}', 'danger')
    return redirect(url_for('crud_empleados'))



#
@app.route('/empleados/actualizar/<int:id_empleado>', methods=['POST'])
def actualizar_empleado(id_empleado):
    if 'usuario' not in session: return redirect(url_for('login'))
    
    tandas_labor = ['Matutina', 'Vespertina', 'Nocturna']
    estados = ['Activo', 'Inactivo']

    nombre = request.form.get('nombre', '').strip()
    cedula = request.form.get('cedula', '').strip()
    tanda_labor = request.form.get('tanda_labor')
    fecha_ingreso_str = request.form.get('fecha_ingreso')
    estado = request.form.get('estado')
    
    errores = []
    fecha_ingreso_valida = None

    if not nombre:
        errores.append("El nombre es obligatorio.")
    elif len(nombre) > 100:
        errores.append("El nombre no puede exceder los 100 caracteres.")
        
    cedula_pattern = r'^\d{3}-\d{7}-\d{1}$'
    if not cedula:
        errores.append("La Cédula es obligatoria.")
    elif not re.match(cedula_pattern, cedula):
        errores.append("El formato de la Cédula debe ser 000-0000000-0.")
        
    if tanda_labor not in tandas_labor:
        errores.append("La Tanda Labor seleccionada no es válida.")
        
    if not fecha_ingreso_str:
        errores.append("La Fecha de Ingreso es obligatoria.")
    else:
        try:
            fecha_ingreso_valida = datetime.strptime(fecha_ingreso_str, '%Y-%m-%d').date()
            if fecha_ingreso_valida > datetime.now().date():
                errores.append("La Fecha de Ingreso no puede ser una fecha futura.")
        except ValueError:
            errores.append("El formato de la Fecha de Ingreso debe ser AAAA-MM-DD.")


    if estado not in estados:
        errores.append("El estado seleccionado no es válido.")
        
    if errores:
        for error in errores:
            flash(error, 'danger')
        return redirect(url_for('crud_empleados'))

    exito, mensaje = database.actualizar_empleado(id_empleado, nombre, cedula, tanda_labor, fecha_ingreso_str, estado)
    flash(mensaje, 'success' if exito else 'danger')
    
    return redirect(url_for('crud_empleados'))







##### CRUD EQUIPOS #####
@app.route('/equipos', methods=['GET', 'POST'])
def crud_equipos():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    # Obtener catálogos
    tipos = database.get_tipos_equipo()
    marcas = database.get_marcas()
    modelos = database.get_modelos()
    tecnologias = database.get_tecnologias()

    # IDs válidos (en STRING)
    ids_tipos_validos = {str(t['id_tipo_equipo']) for t in tipos}
    ids_marcas_validas = {str(m['id_marca']) for m in marcas}
    ids_modelos_validos = {str(m['id_modelo']) for m in modelos}
    ids_tecnologias_validas = {str(t['id_tecnologia']) for t in tecnologias}

    estados_equipo = ['Disponible', 'Prestado', 'Mantenimiento', 'Inactivo']

    # ============================
    #          POST INSERT
    # ============================
    if request.method == 'POST':
        no_serie = request.form.get('no_serie', '').strip()
        descripcion = request.form.get('descripcion', '').strip()

        # Nombres coherentes con HTML
        id_tipo = request.form.get('id_tipo_equipo')
        id_marca = request.form.get('id_marca')
        id_modelo = request.form.get('id_modelo')
        id_tec = request.form.get('id_tecnologia')
        estado = request.form.get('estado')

        errores = []

        # Validaciones
        if not no_serie:
            errores.append("El Número de Serie es obligatorio.")
        elif len(no_serie) > 50:
            errores.append("El Número de Serie no puede exceder los 50 caracteres.")

        if not descripcion:
            errores.append("La descripción del equipo es obligatoria.")
        elif len(descripcion) > 150:
            errores.append("La descripción no puede exceder los 150 caracteres.")

        if id_tipo not in ids_tipos_validos:
            errores.append("Debe seleccionar un Tipo de Equipo válido.")
        if id_marca not in ids_marcas_validas:
            errores.append("Debe seleccionar una Marca válida.")
        if id_modelo not in ids_modelos_validos:
            errores.append("Debe seleccionar un Modelo válido.")
        if id_tec not in ids_tecnologias_validas:
            errores.append("Debe seleccionar una Tecnología válida.")
        if estado not in estados_equipo:
            errores.append("El estado seleccionado no es válido.")

        # Resultado
        if errores:
            for error in errores:
                flash(error, 'danger')
        else:
            exito, mensaje = database.insertar_equipo(
                no_serie, descripcion, id_tipo, id_marca, id_modelo, id_tec, estado
            )
            flash(mensaje, 'success' if exito else 'danger')

        return redirect(url_for('crud_equipos'))

    # ============================
    #          GET LISTADO
    # ============================
    buscar = request.args.get('buscar', '').strip()
    id_tipo_equipo = request.args.get('id_tipo_equipo', type=int)
    id_marca_filtro = request.args.get('id_marca', type=int)
    id_modelo_filtro = request.args.get('id_modelo', type=int)
    estado_filtro = request.args.get('estado', '').strip()

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT e.*, 
            t.descripcion AS nombre_tipo,
            m.descripcion AS nombre_marca,
            mo.descripcion AS nombre_modelo,
            tec.descripcion AS nombre_tecnologia
        FROM equipo e
        LEFT JOIN tipo_equipo t ON e.id_tipo_equipo = t.id_tipo_equipo
        LEFT JOIN marca m ON e.id_marca = m.id_marca
        LEFT JOIN modelo mo ON e.id_modelo = mo.id_modelo
        LEFT JOIN tecnologia_conexion tec ON e.id_tecnologia = tec.id_tecnologia
        WHERE 1=1
    """

    params = []

    if buscar:
        query += " AND (e.descripcion LIKE %s OR e.numero_serial LIKE %s)"
        params.extend([f"%{buscar}%", f"%{buscar}%"])

    if id_tipo_equipo:
        query += " AND e.id_tipo_equipo = %s"
        params.append(id_tipo_equipo)

    if id_marca_filtro:
        query += " AND e.id_marca = %s"
        params.append(id_marca_filtro)

    if id_modelo_filtro:
        query += " AND e.id_modelo = %s"
        params.append(id_modelo_filtro)

    if estado_filtro:
        query += " AND e.estado = %s"
        params.append(estado_filtro)

    query += " ORDER BY e.id_equipo DESC"

    cursor.execute(query, params)
    equipos = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'equipos.html',
        equipos=equipos,
        tipos=tipos,
        marcas=marcas,
        modelos=modelos,
        tecnologias=tecnologias,
        estados_equipo=estados_equipo
    )

@app.route('/borrar_equipo/<int:id_equipo>', methods=['POST'])
def borrar_equipo(id_equipo):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM equipo WHERE id_equipo = %s", (id_equipo,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Equipo eliminado correctamente.", "success")
    return redirect(url_for('crud_equipos'))



#
@app.route('/equipos/actualizar/<int:id_equipo>', methods=['POST'])
def actualizar_equipo(id_equipo):
    if 'usuario' not in session: return redirect(url_for('login'))

    tipos = database.get_tipos_equipo()
    marcas = database.get_marcas()
    modelos = database.get_modelos()
    tecnologias = database.get_tecnologias()

    ids_tipos_validos = {str(t['id_tipo_equipo']) for t in tipos}
    ids_marcas_validas = {str(m['id_marca']) for m in marcas}
    ids_modelos_validos = {str(m['id_modelo']) for m in modelos}
    ids_tecnologias_validas = {str(t['id_tecnologia']) for t in tecnologias}
    estados_equipo = ['Disponible', 'En Alquiler', 'Dañado']

    no_serie = request.form.get('no_serie', '').strip()
    descripcion = request.form.get('descripcion', '').strip()
    id_tipo = request.form.get('id_tipo')
    id_marca = request.form.get('id_marca')
    id_modelo = request.form.get('id_modelo')
    id_tec = request.form.get('id_tec')
    estado = request.form.get('estado')
    
    errores = []

    if not no_serie:
        errores.append("El Número de Serie es obligatorio.")
    elif len(no_serie) > 50:
        errores.append("El Número de Serie no puede exceder los 50 caracteres.")
        
    if not descripcion:
        errores.append("La descripción del equipo es obligatoria.")
    elif len(descripcion) > 150:
        errores.append("La descripción no puede exceder los 150 caracteres.")
        
    if id_tipo not in ids_tipos_validos:
        errores.append("Debe seleccionar un Tipo de Equipo válido.")
    if id_marca not in ids_marcas_validas:
        errores.append("Debe seleccionar una Marca válida.")
    if id_modelo not in ids_modelos_validos:
        errores.append("Debe seleccionar un Modelo válido.")
    if id_tec not in ids_tecnologias_validas:
        errores.append("Debe seleccionar una Tecnología válida.")
        
    if estado not in estados_equipo:
        errores.append("El estado del equipo seleccionado no es válido.")
        
    if errores:
        for error in errores:
            flash(error, 'danger')
        return redirect(url_for('crud_equipos'))

    exito, mensaje = database.actualizar_equipo(id_equipo, no_serie, descripcion, id_tipo, id_marca, id_modelo, id_tec, estado)
    flash(mensaje, 'success' if exito else 'danger')
    
    return redirect(url_for('crud_equipos'))


@app.route('/reporte_equipos_pdf')
def reporte_equipos_pdf():
    if 'usuario' not in session: return redirect(url_for('login'))
    

    equipos = database.get_equipos()
    marcas = database.get_marcas()
    modelos = database.get_modelos()
    

    marcas_map = {m['id_marca']: m['descripcion'] for m in marcas}
    modelos_map = {m['id_modelo']: m['descripcion'] for m in modelos}
    
    for equipo in equipos:
        equipo['nombre_marca'] = marcas_map.get(equipo['id_marca'], 'N/A')
        equipo['nombre_modelo'] = modelos_map.get(equipo['id_modelo'], 'N/A')
    

    html_reporte = render_template('reporte_equipos.html', 
                                    equipos=equipos,
                                    fecha_generacion=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


    try:

        pdf = pdfkit.from_string(html_reporte, False, configuration=config)
        

        response = make_response(pdf)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'inline; filename=Reporte_Equipos.pdf'
        return response

    except IOError:
        flash("Error al generar el PDF: La configuración de wkhtmltopdf es incorrecta.", 'danger')
        return redirect(url_for('menu'))

@app.route('/reporte_prestamos_pdf')
def reporte_prestamos_pdf():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.id_prestamo,
            u.nombre AS usuario,
            COALESCE(m.descripcion, e.descripcion) AS equipo,
            e.numero_serial,
            r.fecha_prestamo,
            r.fecha_devolucion,
            r.estado,
            r.comentario
        FROM renta_devolucion r
        JOIN usuario u ON r.id_usuario = u.id_usuario
        JOIN equipo e ON r.id_equipo = e.id_equipo
        LEFT JOIN modelo m ON e.id_modelo = m.id_modelo
        ORDER BY r.fecha_prestamo DESC
    """)

    prestamos = cursor.fetchall()

    cursor.close()
    conn.close()

    # Renderizar HTML del reporte
    html = render_template(
        'reporte_prestamos.html',
        prestamos=prestamos,
        fecha=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    # Crear PDF
    pdf = pdfkit.from_string(html, False, configuration=config)

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=Reporte_Prestamos.pdf'
    return response


if __name__ == '__main__':
    app.run(debug=True)






# app.py (Añadir la nueva ruta de reporte)
