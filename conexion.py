# conexion.py
import mysql.connector

def get_connection():
    """Crea y retorna una nueva conexión a la base de datos."""
    return mysql.connector.connect(
        user='root',
        password='1234',
        host='localhost',
        port=3307,         
        database='audiovisuales_unapec'
    )