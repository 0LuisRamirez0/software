import streamlit as st
import pandas as pd
from logica import criterios

def render():
    st.title("Modelo de Decisión Estratégica")
    st.caption("Evaluación de escenarios bajo incertidumbre utilizando teoría de decisiones.")

    if "dss_alternativas" not in st.session_state:
        st.session_state.dss_alternativas = ["Sucursal Tepic", "Sucursal Atenas", "Sucursal La Antigua"]
        st.session_state.dss_entidades = ["Xalapa", "Xalapa", "La Antigua"]
        st.session_state.dss_escenarios = ["Temporada alta", "Temporada media", "Temporada baja"]
        st.session_state.dss_probabilidades = [0.4, 0.4, 0.2]
        st.session_state.dss_matriz = [
            [1800.0, 1500.0, 900.0],
            [2500.0, 1200.0, 400.0],
            [1500.0, 1100.0, 800.0]
        ]

    st.subheader("Matriz de Pagos (Utilidad estimada en miles de pesos)")
    st.info("Las proyecciones se basan en el análisis de flujo turístico y local. Modifique los valores para evaluar escenarios alternativos.")
    
    df_matriz = pd.DataFrame(st.session_state.dss_matriz, columns=st.session_state.dss_escenarios)
    df_matriz.insert(0, "Entidad", st.session_state.dss_entidades)
    df_matriz.insert(0, "Alternativa", st.session_state.dss_alternativas)

    df_editado = st.data_editor(df_matriz, hide_index=True, use_container_width=True, disabled=["Alternativa", "Entidad"])
    st.session_state.dss_matriz = df_editado[st.session_state.dss_escenarios].values.tolist()

    st.divider()
    
    st.subheader("Probabilidades de Ocurrencia")
    st.markdown("Las probabilidades deben sumar 1.0 (100%) para el cálculo del Valor Monetario Esperado (VME).")
    
    cols_prob = st.columns(len(st.session_state.dss_escenarios))
    probs_actuales = []
    for i, esc in enumerate(st.session_state.dss_escenarios):
        with cols_prob[i]:
            p = st.number_input(esc, min_value=0.0, max_value=1.0, value=float(st.session_state.dss_probabilidades[i]), step=0.05, key=f"prob_{i}")
            probs_actuales.append(p)
    
    st.session_state.dss_probabilidades = probs_actuales
    suma_probs = sum(probs_actuales)
    
    if abs(suma_probs - 1.0) > 0.01:
        st.error(f"Error: Las probabilidades suman {suma_probs:.2f}. Deben sumar exactamente 1.0.")
    else:
        st.success("Validación correcta: Las probabilidades suman 1.0.")

    st.divider()
    
    col_alpha, col_b1, col_b2 = st.columns([2, 1, 1])
    
    with col_alpha:
        alpha = st.slider("Coeficiente de Optimismo (Criterio de Hurwicz)", min_value=0.0, max_value=1.0, value=0.60, step=0.05)
    with col_b1:
        st.button("Recalcular", type="primary", use_container_width=True)
    with col_b2:
        if st.button("Restaurar Valores", use_container_width=True):
            st.session_state.dss_matriz = [
                [1800.0, 1500.0, 900.0],
                [2500.0, 1200.0, 400.0],
                [1500.0, 1100.0, 800.0]
            ]
            st.session_state.dss_probabilidades = [0.4, 0.4, 0.2]
            st.rerun()

    st.divider()
    
    st.subheader("Resultados del Análisis")
    
    if abs(suma_probs - 1.0) <= 0.01:
        tabla_res = criterios.evaluar_matriz(
            matriz=st.session_state.dss_matriz,
            alternativas=st.session_state.dss_alternativas,
            escenarios=st.session_state.dss_escenarios,
            probabilidades=st.session_state.dss_probabilidades,
            alpha=alpha
        )
        st.dataframe(tabla_res, use_container_width=True, hide_index=True)

        conteo = tabla_res["Recomienda"].value_counts()
        ganador = conteo.index[0]
        
        st.markdown("### Consenso de Criterios")
        texto_consenso = " | ".join([f"**{alt}**: {cant}" for alt, cant in conteo.items()])
        st.markdown(f"Resultados: {texto_consenso}")

        if conteo.iloc[0] >= 4:
            st.success(f"Decisión Sugerida: Los criterios coinciden en su mayoría. Se recomienda optar por la alternativa: {ganador}.")
        else:
            st.warning("Análisis: Los criterios no coinciden. Se sugiere convocar a un comité directivo para evaluar cualitativamente la decisión.")
    else:
        st.info("Ajuste las probabilidades para visualizar los resultados del cálculo.")