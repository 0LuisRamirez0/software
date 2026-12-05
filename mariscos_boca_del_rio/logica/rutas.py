
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

DATOS    = BASE / "datos"
ALMACEN  = BASE / "almacen"
BITACORA = BASE / "bitacora"
DSS      = BASE / "dss"

DB_PATH  = BASE / "database.db"

EMPLEADOS = DATOS / "empleados.csv"

FACT_VENTAS  = ALMACEN / "fact_ventas.csv"
DIM_FECHA    = ALMACEN / "dim_fecha.csv"
DIM_PLATILLO = ALMACEN / "dim_platillo.csv"
DIM_SUCURSAL = ALMACEN / "dim_sucursal.csv"
DIM_MESERO   = ALMACEN / "dim_mesero.csv"
METADATA     = ALMACEN / "_metadata.json"

CANCELACIONES = BITACORA / "cancelaciones.csv"

DSS_MATRIZ     = DSS / "dss_matriz_pagos.csv"
DSS_PROBS      = DSS / "dss_probabilidades.csv"
DSS_RESULTADOS = DSS / "dss_resultados.csv"

for _carpeta in (DATOS, ALMACEN, BITACORA, DSS):
    _carpeta.mkdir(parents=True, exist_ok=True)