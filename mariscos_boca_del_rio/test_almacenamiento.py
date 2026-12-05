from logica import rutas
import pandas as pd

print("Buscando el archivo en:", rutas.FACT_VENTAS)
print("¿El archivo existe?", rutas.FACT_VENTAS.exists())

if rutas.FACT_VENTAS.exists():
    df = pd.read_csv(rutas.FACT_VENTAS)
    print("\n¡El archivo existe! Contiene", len(df), "filas y", len(df.columns), "columnas.")
    print(df.head(3))
else:
    print("\nERROR 404 El archivo NO existe. El ETL no lo está guardando donde debe.")