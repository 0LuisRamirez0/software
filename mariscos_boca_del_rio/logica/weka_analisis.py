import pandas as pd
from logica import db
from itertools import combinations
import warnings

warnings.filterwarnings("ignore")

def ejecutar_analisis_weka():
    """
    Analiza patrones de compra (Canasta de Mercado).
    Usa Python puro para garantizar que siempre funcione y solo muestre reglas de =1 (compras reales).
    """
    
    # Extraer los datos de MySQL con la consulta SQL
    query = """
        SELECT t.folio, p.nombre as platillo
        FROM tickets t
        INNER JOIN ticket_detalle d ON t.folio = d.folio
        INNER JOIN platillos p ON d.platillo_clave = p.clave
        WHERE t.status = 'Activa'
    """
    
    try:
        conn = db.obtener_conexion()
        df = pd.read_sql(query, conn)
        conn.close()
    except Exception as e:
        return f"Error al conectar a MySQL: {e}"

    if df.empty:
        return "No hay suficientes datos de ventas. Simula algunas ventas en la Caja primero."

    df_weka = pd.crosstab(df['folio'], df['platillo'])
    df_weka = df_weka.applymap(lambda x: 1 if x > 0 else 0)

    reglas_encontradas = []
    
    columnas = df_weka.columns
    
    for p1, p2 in combinations(columnas, 2):
        compras_p1 = df_weka[p1].sum()
        compras_juntos = ((df_weka[p1] == 1) & (df_weka[p2] == 1)).sum()
        
        if compras_p1 > 0:
            confianza = compras_juntos / compras_p1
            
            if confianza >= 0.15 and compras_juntos >= 3:
                reglas_encontradas.append({
                    "Regla": f"{p1} ==> {p2}",
                    "Confianza": f"{confianza * 100:.1f}%",
                    "Veces": compras_juntos
                })

        compras_p2 = df_weka[p2].sum()
        if compras_p2 > 0:
            confianza_inv = compras_juntos / compras_p2
            if confianza_inv >= 0.15 and compras_juntos >= 3:
                reglas_encontradas.append({
                    "Regla": f"{p2} ==> {p1}",
                    "Confianza": f"{confianza_inv * 100:.1f}%",
                    "Veces": compras_juntos
                })

    if not reglas_encontradas:
        return "No se encontraron patrones fuertes. Intenta simular más ventas (necesitas al menos 3 tickets con los mismos platillos)."
    
    df_reglas = pd.DataFrame(reglas_encontradas).drop_duplicates(subset=['Regla'])
    df_reglas = df_reglas.sort_values(by='Confianza', ascending=False)
    
    resultado_texto = "Reglas de Asociación (Análisis de Patrones):\n\n"
    for index, (i, row) in enumerate(df_reglas.head(15).iterrows()):
        resultado_texto += f"{index+1}. {row['Regla']}  <conf: {row['Confianza']}> (Se vendieron juntos {row['Veces']} veces)\n"

    return resultado_texto