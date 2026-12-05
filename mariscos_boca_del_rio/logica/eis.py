import pandas as pd
from logica import db, etl

def cargar_datos_almacen() -> dict:
    fact = etl.obtener_data_hechos() 
    if fact.empty:
        return {}

    # Traemos las dimensiones
    dim_sucursal = db.obtener_datos("sucursales")
    dim_platillo = db.obtener_datos("platillos")
    
    return {"fact": fact, "dim_sucursal": dim_sucursal, "dim_platillo": dim_platillo}

def calcular_kpis(fact: pd.DataFrame) -> dict:
    if fact.empty:
        return {k: 0 for k in ["ventas", "utilidad", "margen_pct", "cuentas", "ticket_promedio", "cumplimiento"]}

    ventas = fact["importe"].sum()
    utilidad = fact["margen"].sum()
    margen_pct = (utilidad / ventas * 100) if ventas > 0 else 0
    cuentas = fact["folio"].nunique()
    ticket_promedio = ventas / cuentas if cuentas > 0 else 0
    
    meta = ventas / 0.95 if ventas > 0 else 1  
    cumplimiento = (ventas / meta * 100) if meta > 0 else 0

    return {
        "ventas": ventas, "utilidad": utilidad, "margen_pct": margen_pct,
        "cuentas": cuentas, "ticket_promedio": ticket_promedio, "cumplimiento": cumplimiento
    }

def ventas_por_sucursal(fact: pd.DataFrame, dim_sucursal: pd.DataFrame) -> pd.DataFrame:
    if fact.empty: return pd.DataFrame()
    df = fact.groupby("sucursal_id").agg(ventas=("importe", "sum"), utilidad=("margen", "sum")).reset_index()
    df = df.merge(dim_sucursal[["id", "nombre"]], left_on="sucursal_id", right_on="id")
    df["margen_pct"] = (df["utilidad"] / df["ventas"] * 100).round(1)
    return df.sort_values("ventas", ascending=False)

def ventas_por_categoria(fact: pd.DataFrame, dim_platillo: pd.DataFrame, sucursal_id: int = None) -> pd.DataFrame:
    if fact.empty: return pd.DataFrame()
    df = fact.copy()
    if sucursal_id: df = df[df["sucursal_id"] == sucursal_id]

    df = df.merge(dim_platillo[["clave", "nombre"]], left_on="platillo_clave", right_on="clave")
    cat = df.groupby("nombre").agg(ventas=("importe", "sum"), utilidad=("margen", "sum")).reset_index()
    cat = cat.rename(columns={"nombre": "categoria"})
    
    cat["margen_pct"] = (cat["utilidad"] / cat["ventas"] * 100).round(1)
    cat["pct_sucursal"] = (cat["ventas"] / cat["ventas"].sum() * 100).round(1)
    return cat.sort_values("ventas", ascending=False)

def participacion_por_sucursal(fact: pd.DataFrame, dim_sucursal: pd.DataFrame) -> pd.DataFrame:
    if fact.empty: return pd.DataFrame()
    df = fact.groupby("sucursal_id")["importe"].sum().reset_index()
    df = df.merge(dim_sucursal[["id", "nombre"]], left_on="sucursal_id", right_on="id")
    df["porcentaje"] = (df["importe"] / df["importe"].sum() * 100).round(1)
    return df

def ventas_diarias(fact: pd.DataFrame, sucursal_id: int) -> pd.DataFrame:
    if fact.empty: return pd.DataFrame()
    df = fact[fact["sucursal_id"] == sucursal_id]
    
    df_dias = df.groupby(df["fecha"].dt.date)["importe"].sum().reset_index()
    df_dias = df_dias.sort_values("fecha")
    
    promedio = df_dias["importe"].mean()
    df_dias["estatus_dia"] = df_dias["importe"].apply(lambda x: "Buen día (≥ promedio)" if x >= promedio else "Bajo promedio")
    return df_dias