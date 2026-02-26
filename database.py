
from conexion import get_connection


# CRUD MARCAS

def get_marcas(descripcion=None, estado=None):
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT * FROM marca WHERE 1=1"
        params = []

        if descripcion:
            sql += " AND descripcion LIKE %s"
            params.append(f"%{descripcion}%")
        if estado:
            sql += " AND estado = %s"
            params.append(estado)

        cursor.execute(sql, tuple(params))
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados
    except Exception as e:
        print("Error get_marcas:", e)
        return []
def insertar_marca(descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO marca (descripcion, estado) VALUES (%s, %s)"
        cursor.execute(sql, (descripcion, estado))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Marca '{descripcion}' guardada con éxito"
    except Exception as e:
        return False, f"Error al insertar marca: {e}"

def actualizar_marca(id_marca, descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "UPDATE marca SET descripcion=%s, estado=%s WHERE id_marca=%s"
        cursor.execute(sql, (descripcion, estado, id_marca))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Marca ID {id_marca} actualizada"
    except Exception as e:
        return False, f"Error al actualizar marca: {e}"

def borrar_marca(id_marca):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM marca WHERE id_marca=%s"
        cursor.execute(sql, (id_marca,))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Marca ID {id_marca} eliminada"
    except Exception as e:
        return False, f"Error al eliminar marca: {e}"



# CRUD TIPO DE EQUIPO

def get_tipos_equipo():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tipo_equipo")
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados
    except Exception as e:
        print("Error get_tipos_equipo:", e)
        return []

def insertar_tipo_equipo(descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO tipo_equipo (descripcion, estado) VALUES (%s, %s)"
        cursor.execute(sql, (descripcion, estado))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Tipo de equipo '{descripcion}' guardado"
    except Exception as e:
        return False, f"Error al insertar tipo de equipo: {e}"

def actualizar_tipo_equipo(id_tipo_equipo, descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "UPDATE tipo_equipo SET descripcion=%s, estado=%s WHERE id_tipo_equipo=%s"
        cursor.execute(sql, (descripcion, estado, id_tipo_equipo))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Tipo de equipo ID {id_tipo_equipo} actualizado"
    except Exception as e:
        return False, f"Error al actualizar tipo de equipo: {e}"

def borrar_tipo_equipo(id_tipo_equipo):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM tipo_equipo WHERE id_tipo_equipo=%s"
        cursor.execute(sql, (id_tipo_equipo,))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Tipo de equipo ID {id_tipo_equipo} eliminado"
    except Exception as e:
        return False, f"Error al eliminar tipo de equipo: {e}"



# CRUD TECNOLOGIAS

def get_tecnologias():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tecnologia_conexion")
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados
    except Exception as e:
        print("Error get_tecnologias:", e)
        return []

def insertar_tecnologia(descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO tecnologia_conexion (descripcion, estado) VALUES (%s, %s)"
        cursor.execute(sql, (descripcion, estado))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Tecnología '{descripcion}' guardada"
    except Exception as e:
        return False, f"Error al insertar tecnología: {e}"

def actualizar_tecnologia(id_tecnologia, descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "UPDATE tecnologia_conexion SET descripcion=%s, estado=%s WHERE id_tecnologia=%s"
        cursor.execute(sql, (descripcion, estado, id_tecnologia))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Tecnología ID {id_tecnologia} actualizada"
    except Exception as e:
        return False, f"Error al actualizar tecnología: {e}"

def borrar_tecnologia(id_tecnologia):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM tecnologia_conexion WHERE id_tecnologia=%s"
        cursor.execute(sql, (id_tecnologia,))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Tecnología ID {id_tecnologia} eliminada"
    except Exception as e:
        return False, f"Error al eliminar tecnología: {e}"



# CRUD MODELOS

def get_modelos():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM modelo")
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados
    except Exception as e:
        print("Error get_modelos:", e)
        return []

def insertar_modelo(id_marca, descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO modelo (id_marca, descripcion, estado) VALUES (%s, %s, %s)"
        cursor.execute(sql, (id_marca, descripcion, estado))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Modelo '{descripcion}' guardado"
    except Exception as e:
        return False, f"Error al insertar modelo: {e}"

def actualizar_modelo(id_modelo, id_marca, descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "UPDATE modelo SET id_marca=%s, descripcion=%s, estado=%s WHERE id_modelo=%s"
        cursor.execute(sql, (id_marca, descripcion, estado, id_modelo))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Modelo ID {id_modelo} actualizado"
    except Exception as e:
        return False, f"Error al actualizar modelo: {e}"

def borrar_modelo(id_modelo):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM modelo WHERE id_modelo=%s"
        cursor.execute(sql, (id_modelo,))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Modelo ID {id_modelo} eliminado"
    except Exception as e:
        return False, f"Error al eliminar modelo: {e}"



# CRUD USUARIOS

def get_usuarios():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuario")
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados
    except Exception as e:
        print("Error get_usuarios:", e)
        return []

def insertar_usuario(nombre, cedula, carnet, tipo_usuario, tipo_persona, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """INSERT INTO usuario 
                 (nombre, cedula, numero_carnet, tipo_usuario, tipo_persona, estado) 
                 VALUES (%s, %s, %s, %s, %s, %s)"""
        cursor.execute(sql, (nombre, cedula, carnet, tipo_usuario, tipo_persona, estado))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Usuario '{nombre}' guardado"
    except Exception as e:
        return False, f"Error al insertar usuario: {e}"

def actualizar_usuario(id_usuario, nombre, cedula, carnet, tipo_usuario, tipo_persona, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """UPDATE usuario SET nombre=%s, cedula=%s, numero_carnet=%s, 
                 tipo_usuario=%s, tipo_persona=%s, estado=%s WHERE id_usuario=%s"""
        cursor.execute(sql, (nombre, cedula, carnet, tipo_usuario, tipo_persona, estado, id_usuario))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Usuario ID {id_usuario} actualizado"
    except Exception as e:
        return False, f"Error al actualizar usuario: {e}"

def borrar_usuario(id_usuario):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM usuario WHERE id_usuario=%s"
        cursor.execute(sql, (id_usuario,))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Usuario ID {id_usuario} eliminado"
    except Exception as e:
        return False, f"Error al eliminar usuario: {e}"



# CRUD EMPLEADOS

def get_empleados():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM empleado")
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados
    except Exception as e:
        print("Error get_empleados:", e)
        return []
    
def insertar_empleado(nombre, cedula, tanda_labor, fecha_ingreso, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """INSERT INTO empleado 
                 (nombre, cedula, tanda_labor, fecha_ingreso, estado) 
                 VALUES (%s, %s, %s, %s, %s)"""
        cursor.execute(sql, (nombre, cedula, tanda_labor, fecha_ingreso, estado))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Empleado '{nombre}' guardado con éxito"
    except Exception as e:
        print("Error al insertar empleado:", e)
        return False, f"Error al insertar empleado: {e}"
def actualizar_empleado(id_empleado, nombre, cedula, tanda_labor, fecha_ingreso, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """UPDATE empleado 
                 SET nombre=%s, cedula=%s, tanda_labor=%s, fecha_ingreso=%s, estado=%s
                 WHERE id_empleado=%s"""
        cursor.execute(sql, (nombre, cedula, tanda_labor, fecha_ingreso, estado, id_empleado))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Empleado ID {id_empleado} actualizado con éxito"
    except Exception as e:
        return False, f"Error al actualizar empleado: {e}"

def borrar_empleado(id_empleado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM empleado WHERE id_empleado=%s"
        cursor.execute(sql, (id_empleado,))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Empleado ID {id_empleado} eliminado con éxito"
    except Exception as e:
        return False, f"Error al eliminar empleado: {e}"



# CRUD EQUIPOS

def get_equipos():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                e.*,
                t.descripcion AS nombre_tipo,
                m.descripcion AS nombre_marca,
                mo.descripcion AS nombre_modelo,
                tec.descripcion AS nombre_tecnologia
            FROM equipo e
            LEFT JOIN tipo_equipo t ON e.id_tipo_equipo = t.id_tipo_equipo
            LEFT JOIN marca m ON e.id_marca = m.id_marca
            LEFT JOIN modelo mo ON e.id_modelo = mo.id_modelo
            LEFT JOIN tecnologia_conexion tec ON e.id_tecnologia = tec.id_tecnologia
            ORDER BY e.id_equipo DESC
        """)
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados

    except Exception as e:
        print("Error get_equipos:", e)
        return []
    
def insertar_equipo(no_serie, descripcion, id_tipo, id_marca, id_modelo, id_tec, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        sql = """
            INSERT INTO equipo (
                numero_serial,
                descripcion,
                id_tipo_equipo,
                id_marca,
                id_modelo,
                id_tecnologia,
                estado
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        valores = (no_serie, descripcion, id_tipo, id_marca, id_modelo, id_tec, estado)

        cursor.execute(sql, valores)
        conn.commit()

        cursor.close()
        conn.close()

        return True, "Equipo registrado exitosamente."

    except Exception as e:
        print("Error insertar_equipo:", e)
        return False, f"Error al registrar el equipo: {e}"
    
def actualizar_equipo(id_equipo, no_serie, descripcion, id_tipo, id_marca, id_modelo, id_tec, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """UPDATE equipo SET 
                 no_serie=%s, descripcion=%s, id_tipo_equipo=%s, id_marca=%s, 
                 id_modelo=%s, id_tecnologia=%s, estado=%s
                 WHERE id_equipo=%s"""
        cursor.execute(sql, (no_serie, descripcion, id_tipo, id_marca, id_modelo, id_tec, estado, id_equipo))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Equipo ID {id_equipo} actualizado con éxito"
    except Exception as e:
        return False, f"Error al actualizar equipo: {e}"

def borrar_equipo(id_equipo):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM equipo WHERE id_equipo=%s"
        cursor.execute(sql, (id_equipo,))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Equipo ID {id_equipo} eliminado con éxito"
    except Exception as e:
        return False, f"Error al eliminar equipo: {e}"
    



# CRUD MODELOS

def get_modelos():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM modelo")
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados
    except Exception as e:
        print("Error get_modelos:", e)
        return []

def insertar_modelo(id_marca, descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO modelo (id_marca, descripcion, estado) VALUES (%s, %s, %s)"
        cursor.execute(sql, (id_marca, descripcion, estado))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Modelo '{descripcion}' guardado con éxito"
    except Exception as e:
        return False, f"Error al insertar modelo: {e}"

def actualizar_modelo(id_modelo, id_marca, descripcion, estado):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "UPDATE modelo SET id_marca=%s, descripcion=%s, estado=%s WHERE id_modelo=%s"
        cursor.execute(sql, (id_marca, descripcion, estado, id_modelo))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Modelo ID {id_modelo} actualizado con éxito"
    except Exception as e:
        return False, f"Error al actualizar modelo: {e}"

def borrar_modelo(id_modelo):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM modelo WHERE id_modelo=%s"
        cursor.execute(sql, (id_modelo,))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Modelo ID {id_modelo} eliminado con éxito"
    except Exception as e:
        return False, f"Error al eliminar modelo: {e}"


