import pandas as pd
from logica import db

def obtener_todos_los_datos():
    """Trae la tabla de hechos completa con nombres de sucursales y meses."""
    query = """
        SELECT 
            s.nombre as sucursal,
            p.nombre as platillo,
            MONTH(t.fecha) as mes,
            SUM(d.cantidad) as cantidad_vendida
        FROM tickets t
        JOIN sucursales s ON t.sucursal_id = s.id
        JOIN ticket_detalle d ON t.folio = d.folio
        JOIN platillos p ON d.platillo_clave = p.clave
        WHERE t.status = 'Activa'
        GROUP BY s.nombre, p.nombre, MONTH(t.fecha)
    """
    try:
        conn = db.obtener_conexion()
        df = pd.read_sql(query, conn)
        conn.close()
        
        if not df.empty:
            df["cantidad_vendida"] = pd.to_numeric(df["cantidad_vendida"], errors='coerce').fillna(0)
            
        return df
    except Exception as e:
        print(f"Error en obtener_todos_los_datos: {e}")
        return pd.DataFrame()

def analisis_ventas_totales():
    """Agrupa las ventas totales de todos los platillos (Global)."""
    try:
        df = obtener_todos_los_datos()
        if df.empty: return pd.DataFrame()
        
        df_agrupado = df.groupby("platillo")["cantidad_vendida"].sum().reset_index()
        df_agrupado = df_agrupado.sort_values("cantidad_vendida", ascending=False)
        return df_agrupado
    except Exception:
        return pd.DataFrame()

def comparativa_sucursales():
    """Crea una tabla cruzada (Pivot) para comparar ventas entre sucursales."""
    try:
        df = obtener_todos_los_datos()
        if df.empty: return pd.DataFrame()
        
        df_suc = df.groupby(["platillo", "sucursal"])["cantidad_vendida"].sum().unstack(fill_value=0)
        return df_suc
    except Exception:
        return pd.DataFrame()

def ventas_por_temporada():
    """Clasifica las ventas por temporadas basadas en el mes."""
    try:
        df = obtener_todos_los_datos()
        if df.empty: return pd.DataFrame()
        
        def clasificar_mes(mes):
            if mes in [6, 7, 8]: return "Verano (Alta)"
            elif mes in [11, 12]: return "Invierno (Baja)"
            else: return "Media"
        
        df["temporada"] = df["mes"].apply(clasificar_mes)
        df_temp = df.groupby(["platillo", "temporada"])["cantidad_vendida"].sum().unstack(fill_value=0)
        return df_temp
    except Exception:
        return pd.DataFrame()

def ventas_del_dia():
    """Consulta las ventas de la fecha actual (HOY)."""
    from datetime import date
    hoy = date.today().strftime('%Y-%m-%d')
    
    query = f"""
        SELECT s.nombre as sucursal, SUM(t.total) as total_venta
        FROM tickets t
        JOIN sucursales s ON t.sucursal_id = s.id
        WHERE t.fecha = '{hoy}' AND t.status = 'Activa'
        GROUP BY s.nombre
    """
    try:
        conn = db.obtener_conexion()
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()

def ventas_por_hora_hoy_vs_ayer():
    """Obtiene las ventas por hora comparando hoy vs ayer."""
    from datetime import datetime, timedelta
    
    query = """
        SELECT 
            HOUR(hora) as hora, 
            DATE(fecha) as fecha, 
            SUM(total) as ventas
        FROM tickets
        WHERE DATE(fecha) >= DATE_SUB(CURDATE(), INTERVAL 1 DAY) 
          AND status = 'Activa'
        GROUP BY HOUR(hora), DATE(fecha)
        ORDER BY HOUR(hora) ASC
    """
    try:
        conn = db.obtener_conexion()
        df = pd.read_sql(query, conn)
        conn.close()
        
        if df.empty:
            return pd.DataFrame()
            
        df['fecha_str'] = df['fecha'].astype(str)
        df['ventas'] = pd.to_numeric(df['ventas'], errors='coerce').fillna(0)
        
        df_pivot = df.pivot(index='hora', columns='fecha_str', values='ventas').fillna(0).reset_index()
        
        hoy_str = datetime.now().strftime('%Y-%m-%d')
        ayer_str = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        df_pivot.rename(columns={hoy_str: 'Hoy', ayer_str: 'Ayer'}, inplace=True)
        
        if 'Hoy' not in df_pivot.columns: df_pivot['Hoy'] = 0.0
        if 'Ayer' not in df_pivot.columns: df_pivot['Ayer'] = 0.0
            
        df_pivot['hora_str'] = df_pivot['hora'].apply(lambda x: f"{int(x):02d}:00")
            
        return df_pivot[['hora_str', 'Ayer', 'Hoy']]
        
    except Exception as e:
        print(f"Error en ventas_por_hora_hoy_vs_ayer: {e}")
        return pd.DataFrame()