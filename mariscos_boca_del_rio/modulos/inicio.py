import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import os
from logica import analisis_ventas

def render():
    st.markdown("""
    <style>
    .stButton > button {
        width: 100%; border-radius: 20px; background-color: #00A8E8;
        color: white; font-weight: bold; border: none; padding: 10px; margin-bottom: 5px;
    }
    .stButton > button:hover { background-color: #007BFF; color: white; }
    </style>
    """, unsafe_allow_html=True)

    st.title("Panel de Control")
    st.caption("Análisis de operaciones en tiempo real — Mariscos Boca del Río")
    st.divider()

    col_menu, col_grafica = st.columns([1, 3])
    
    with col_menu:
        st.subheader("Módulos")
        if st.button("Caja (TPS)"):
            st.query_params["modulo"] = "TPS"
            st.rerun()
        if st.button("Almacén (ETL)"):
            st.query_params["modulo"] = "ETL"
            st.rerun()
        if st.button("Indicadores (EIS)"):
            st.query_params["modulo"] = "EIS"
            st.rerun()
        if st.button("Decisión (DSS)"):
            st.query_params["modulo"] = "DSS"
            st.rerun()
        if st.button("Weka (Minería)"):
            st.query_params["modulo"] = "Weka"
            st.rerun()
        if st.button("Análisis Gerencial"):
            st.query_params["modulo"] = "Analisis"
            st.rerun()

    with col_grafica:
        st.subheader("Operaciones Actuales (Hoy vs Ayer)")
        
        col_logo, col_titulo = st.columns([1, 8])
        with col_logo:
            if os.path.exists("logo.png"):
                st.image("logo.png", width=80)
        with col_titulo:
            st.caption("ventas acumuladas por horario.")
        
        df_horas = analisis_ventas.ventas_por_hora_hoy_vs_ayer()
        
        st.write("**Datos de ventas registradas:**")
        st.dataframe(df_horas) 

        if df_horas.empty:
            st.error("No se encontraron datos en la consulta SQL.")
            fig = go.Figure(data=[go.Bar(x=['13:00', '14:00', '15:00'], y=[1000, 2500, 1800], name='Prueba')])
            fig.update_layout(title="Gráfica de Prueba (Datos Inventados)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            try:
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=df_horas['hora_str'].tolist(), 
                    y=df_horas['Ayer'].tolist(),
                    name='Ayer', marker_color='#A0AEC0'
                ))
                
                fig.add_trace(go.Bar(
                    x=df_horas['hora_str'].tolist(), 
                    y=df_horas['Hoy'].tolist(),
                    name='Hoy', marker_color='#5CBF60'
                ))
                
                fig.update_layout(
                    barmode='group',
                    xaxis_title="Hora del día",
                    yaxis_title="Ventas ($)",
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    margin=dict(l=0, r=0, t=30, b=0),
                    height=400
                )
                
                st.plotly_chart(fig, use_container_width=True)

                total_hoy = df_horas['Hoy'].sum()
                total_ayer = df_horas['Ayer'].sum()
                diferencia = total_hoy - total_ayer
                
                col_m1, col_m2, col_m3 = st.columns(3)
                col_m1.metric("Ventas Hoy", f"${total_hoy:,.2f}")
                col_m2.metric("Ventas Ayer", f"${total_ayer:,.2f}")
                delta_color = "normal" if diferencia >= 0 else "inverse"
                col_m3.metric("Diferencia", f"${diferencia:,.2f}", delta=f"{diferencia:,.2f}", delta_color=delta_color)
                
            except Exception as e:
                st.error(f"Error al dibujar la gráfica: {e}")