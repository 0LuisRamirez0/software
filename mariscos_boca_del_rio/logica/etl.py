import pandas as pd
from datetime import datetime
from logica import db

def obtener_data_hechos() -> pd.DataFrame:
    """
    Hace un JOIN entre ticket_detalle, tickets y platillos para traer
    la información consolidada de las ventas (Tabla de Hechos).
    """
    query = """
        SELECT 
            t.folio,
            t.fecha,
            YEAR(t.fecha) as anio,
            MONTH(t.fecha) as mes,
            t.sucursal_id,
            t.mesero_id,
            t.mesa,
            d.platillo_clave,
            d.cantidad,
            d.precio,
            d.importe,
            p.costo,
            (p.costo * d.cantidad) as costo_total,
            (d.importe - (p.costo * d.cantidad)) as margen
        FROM tickets t
        INNER JOIN ticket_detalle d ON t.folio = d.folio
        INNER JOIN platillos p ON d.platillo_clave = p.clave
        WHERE t.status = 'Activa'
    """
    try:
        conn = db.obtener_conexion()
        df = pd.read_sql(query, conn)
        conn.close()
        
        df["fecha"] = pd.to_datetime(df["fecha"])
        return df
    except Exception as e:
        print(f"Error en ETL: {e}")
        return pd.DataFrame()

def leer_metadata() -> dict:
    return {
        "ultima_carga": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "filas_cargadas": len(obtener_data_hechos()),
        "tickets_procesados": "En vivo",
        "tickets_cancelados_excluidos": "En vivo"
    }