"""Lógica del módulo TPS (Caja) conectado a MySQL."""
import pandas as pd
from datetime import datetime
import random
from logica import db

def cargar_sucursales() -> pd.DataFrame:
    return db.obtener_datos("sucursales")

def cargar_platillos() -> pd.DataFrame:
    return db.obtener_datos("platillos")

def cargar_tickets() -> pd.DataFrame:
    return db.obtener_datos("tickets")

def cargar_detalle() -> pd.DataFrame:
    return db.obtener_datos("ticket_detalle")

def cargar_meseros() -> pd.DataFrame:

    query = "SELECT id, nombre FROM empleados WHERE puesto IN ('Mesero', 'Capitán de Meseros') AND estatus = 'Activo'"
    try:
        conn = db.obtener_conexion()
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()

def cargar_meseros_por_sucursal(sucursal_id: int) -> pd.DataFrame:
    query = """
        SELECT id, nombre 
        FROM empleados 
        WHERE (LOWER(puesto) LIKE 'meser%' OR LOWER(puesto) LIKE 'capit%') 
          AND LOWER(estatus) = 'activo' 
          AND sucursal_id = %s
    """
    try:
        conn = db.obtener_conexion()
        df = pd.read_sql(query, conn, params=(sucursal_id,))
        conn.close()
        return df
    except Exception as e:
        print(f"Error: {e}")
        return pd.DataFrame()

def cargar_categorias() -> pd.DataFrame:
    return db.obtener_datos("categorias")

def cargar_subcategorias() -> pd.DataFrame:
    return db.obtener_datos("subcategorias")

def generar_folio() -> str:
    """Genera un folio único con el formato T-AÑO-NÚMERO (Ej. T-26-8472)."""
    from datetime import datetime
    anio = datetime.now().strftime("%y") 
    
    numero = random.randint(1000, 9999)
    
    return f"T-{anio}-{numero}"

def calcular_margen(precio: float, costo: float) -> float:
    if precio <= 0: return 0.0
    return round((precio - costo) / precio * 100, 1)

def cobrar_ticket(sucursal_id: int, mesa: int, mesero_id: str, renglones: list) -> tuple[bool, str]:
    if not renglones:
        return False, "El ticket está vacío."

    folio = generar_folio()
    ahora = datetime.now()
    total = sum(r["cantidad"] * r["precio"] for r in renglones)

    try:
        sql_ticket = """
            INSERT INTO tickets (folio, fecha, hora, sucursal_id, mesa, mesero_id, total, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        valores_ticket = (folio, ahora.strftime("%Y-%m-%d"), ahora.strftime("%H:%M:%S"), 
                          sucursal_id, mesa, mesero_id, total, "Activa")
        
        if not db.ejecutar_query(sql_ticket, valores_ticket):
            return False, "Error al guardar el ticket en la BD."

        for i, r in enumerate(renglones):
            sql_detalle = """
                INSERT INTO ticket_detalle (folio, renglon, platillo_clave, cantidad, precio, importe)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            valores_detalle = (folio, i + 1, r["platillo_clave"], r["cantidad"], 
                               r["precio"], (r["cantidad"] * r["precio"]))
            db.ejecutar_query(sql_detalle, valores_detalle)

        return True, folio
    except Exception as e:
        return False, f"Error: {e}"

def cancelar_ticket(folio: str, motivo: str) -> bool:
    sql = "UPDATE tickets SET status = 'Cancelada', motivo_cancelacion = %s WHERE folio = %s"
    return db.ejecutar_query(sql, (motivo, folio))

def cargar_empleados() -> pd.DataFrame:
    query = """
        SELECT e.id, e.nombre, e.puesto, e.turno, e.estatus, e.sucursal_id, s.nombre as sucursal
        FROM empleados e
        LEFT JOIN sucursales s ON e.sucursal_id = s.id
    """
    try:
        conn = db.obtener_conexion()
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Error al cargar empleados: {e}")
        return pd.DataFrame()

def agregar_empleado(id_emp: str, nombre: str, puesto: str, turno: str, sucursal_id: int) -> bool:
    sql = """
        INSERT INTO empleados (id, nombre, puesto, turno, estatus, sucursal_id) 
        VALUES (%s, %s, %s, %s, 'Activo', %s)
    """
    return db.ejecutar_query(sql, (id_emp, nombre, puesto, turno, sucursal_id))

def simular_dia_ventas(sucursal_id: int) -> bool:
    import random
    from datetime import datetime
    
    platillos = cargar_platillos()
    meseros = cargar_meseros_por_sucursal(sucursal_id)
    
    if platillos.empty or meseros.empty:
        return False 

    try:
        for _ in range(5): 
            n_renglones = random.randint(1, 4)
            renglones = []
            
            seleccion = platillos.sample(n=min(n_renglones, len(platillos)))
            for _, p in seleccion.iterrows():
                cant = random.randint(1, 3)
                renglones.append({
                    "platillo_clave": p["clave"],
                    "cantidad": cant,
                    "precio": float(p["precio"]),
                })
            
            mesero = meseros.sample(n=1).iloc[0]
            mesa = random.randint(1, 15)
            
            folio = generar_folio()
            ahora = datetime.now()
            total = sum(r["cantidad"] * r["precio"] for r in renglones)
            sql_ticket = """
                INSERT INTO tickets (folio, fecha, hora, sucursal_id, mesa, mesero_id, total, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'Activa')
            """
            db.ejecutar_query(sql_ticket, (folio, ahora.strftime("%Y-%m-%d"), ahora.strftime("%H:%M:%S"), 
                                           sucursal_id, mesa, mesero["id"], total))
            for i, r in enumerate(renglones):
                sql_detalle = """
                    INSERT INTO ticket_detalle (folio, renglon, platillo_clave, cantidad, precio, importe)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                db.ejecutar_query(sql_detalle, (folio, i + 1, r["platillo_clave"], r["cantidad"], 
                                                r["precio"], (r["cantidad"] * r["precio"])))
            
        return True
    except Exception as e:
        print(f"Error simulando ventas: {e}")
        return False

def cambiar_estatus_platillo(clave: str, nuevo_estatus: str) -> bool:
    """Actualiza el estatus de un platillo."""
    sql = "UPDATE platillos SET estatus = %s WHERE clave = %s"
    return db.ejecutar_query(sql, (nuevo_estatus, clave))

def agregar_platillo(clave: str, nombre: str, precio: float, costo: float) -> tuple[bool, str]:
    """Agrega un platillo nuevo a MySQL."""
    try:
        # Verificamos si ya existe
        df = db.obtener_datos("platillos")
        if not df.empty and clave in df["clave"].values:
            return False, f"La clave {clave} ya existe."

        sql = """
            INSERT INTO platillos (clave, nombre, precio, costo, estatus, categoria_id, subcategoria_id, tipo_cocina) 
            VALUES (%s, %s, %s, %s, 'Activo', 1, 1, 'General')
        """
        exito = db.ejecutar_query(sql, (clave, nombre, precio, costo))
        if exito:
            return True, f"Platillo {clave} agregado."
        return False, "Error en la base de datos."
    except Exception as e:
        return False, f"Error: {e}"

def generar_ventas_ayer():
    """Genera 5 tickets de prueba con la fecha de ayer para llenar la gráfica."""
    from datetime import datetime, timedelta
    import random
    
    ayer = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    platillos = cargar_platillos()
    meseros = cargar_meseros()
    
    if platillos.empty or meseros.empty:
        return False
        
    try:
        for i in range(5):
            folio = generar_folio()
            mesero = meseros.sample(1).iloc[0]
            sucursal = random.randint(1, 3)
            seleccion = platillos.sample(2)
            total = sum([p['precio'] * 2 for _, p in seleccion.iterrows()])
            sql = """
                INSERT IGNORE INTO tickets (folio, fecha, hora, sucursal_id, mesa, mesero_id, total, status) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'Activa')
            """
            hora = f"{random.randint(13, 21)}:00:00"
            db.ejecutar_query(sql, (folio, ayer, hora, sucursal, random.randint(1, 10), mesero['id'], total))
            
        return True
    except Exception as e:
        print(f"Error generando ventas de ayer: {e}")
        return False