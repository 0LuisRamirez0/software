import numpy as np
import pandas as pd

def evaluar_matriz(matriz: list, alternativas: list, escenarios: list, probabilidades: list, alpha: float) -> pd.DataFrame:
    M = np.array(matriz, dtype=float)
    p = np.array(probabilidades, dtype=float)
    
    if sum(p) > 0:
        p = p / p.sum()

    resultados = []

    # MAXIMIN
    minimos = M.min(axis=1)
    idx_maximin = np.argmax(minimos)
    resultados.append({"Criterio": "Maximin", "Valores": minimos, "Ganador": alternativas[idx_maximin]})

    # MAXIMAX
    maximos = M.max(axis=1)
    idx_maximax = np.argmax(maximos)
    resultados.append({"Criterio": "Maximax", "Valores": maximos, "Ganador": alternativas[idx_maximax]})

    # LAPLACE
    promedios = M.mean(axis=1)
    idx_laplace = np.argmax(promedios)
    resultados.append({"Criterio": "Laplace", "Valores": promedios, "Ganador": alternativas[idx_laplace]})

    # HURWICZ
    hurwicz = (alpha * maximos) + ((1 - alpha) * minimos)
    idx_hurwicz = np.argmax(hurwicz)
    resultados.append({"Criterio": f"Hurwicz (α={alpha:.2f})", "Valores": hurwicz, "Ganador": alternativas[idx_hurwicz]})

    # SAVAGE
    mejor_por_columna = M.max(axis=0)
    arrepentimiento = mejor_por_columna - M
    max_arrepentimiento = arrepentimiento.max(axis=1)
    idx_savage = np.argmin(max_arrepentimiento)
    resultados.append({"Criterio": "Savage", "Valores": max_arrepentimiento, "Ganador": alternativas[idx_savage]})

    # VME
    vme = M.dot(p)
    idx_vme = np.argmax(vme)
    resultados.append({"Criterio": "VME", "Valores": vme, "Ganador": alternativas[idx_vme]})

    filas_tabla = []
    for res in resultados:
        fila = {"Criterio": res["Criterio"]}
        for i, alt in enumerate(alternativas):
            fila[alt] = round(res["Valores"][i], 2)
        fila["Recomienda"] = res["Ganador"]
        filas_tabla.append(fila)

    return pd.DataFrame(filas_tabla)