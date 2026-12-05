import mysql.connector
import pandas as pd

DB_CONFIG = {
    "host": "localhost",     
    "port": 3307,           
    "user": "root",
    "password": "root", 
    "database": "mariscos_boca_rio"
}

def obtener_conexion():
    return mysql.connector.connect(**DB_CONFIG)

def verificar_conexion() -> bool:
    try:
        conn = obtener_conexion()
        if conn.is_connected():
            conn.close()
            return True
    except Exception as e:
        print(f"Error de conexión: {e}")
    return False

def obtener_datos(tabla: str) -> pd.DataFrame:
    """Lee una tabla completa y la devuelve como DataFrame de Pandas."""
    try:
        conn = obtener_conexion()
        df = pd.read_sql(f"SELECT * FROM {tabla}", conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Error al leer la tabla {tabla}: {e}")
        return pd.DataFrame()

def ejecutar_query(query: str, valores: tuple = None) -> bool:
    """Ejecuta un INSERT, UPDATE o DELETE en MySQL."""
    try:
        conn = obtener_conexion()
        cursor = conn.cursor()
        if valores:
            cursor.execute(query, valores)
        else:
            cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Error al ejecutar query: {e}")
        return False