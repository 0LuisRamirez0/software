import streamlit as st
import plotly.express as px
import pandas as pd
from logica import analisis_ventas

def render():
    st.title("Análisis Gerencial")
    st.caption("Inteligencia de negocios: rendimiento de productos y comparativas entre sucursales.")

    df_global = analisis_ventas.analisis_ventas_totales()
    
    if df_global is None or df_global.empty:
        st.warning("No hay ventas registradas. Ingrese comandas en el módulo de Caja para generar datos.")
        return

    tab1, tab2, tab3, tab4 = st.tabs([
        "Productos Más Vendidos", "Productos Menos Vendidos", "Comparativa Sucursales", "Temporadas"
    ])

    with tab1:
        st.subheader("Top 5 de Productos con Mayor Rotación")
        top_5 = df_global.head(5)
        
        fig = px.bar(top_5, x="cantidad_vendida", y="platillo", orientation='h', 
                     color="cantidad_vendida", color_continuous_scale="Greens",
                     labels={"cantidad_vendida": "Unidades", "platillo": "Platillo"})
        fig.update_layout(yaxis={'categoryorder':'total ascending'}, height=400, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)
        
        st.success("Recomendación: Mantener inventario constante de estos productos.")

    with tab2:
        st.subheader("Top 5 de Productos con Menor Rotación")
        bottom_5 = df_global.tail(5)
        
        fig2 = px.bar(bottom_5, x="cantidad_vendida", y="platillo", orientation='h', 
                      color="cantidad_vendida", color_continuous_scale="Reds",
                      labels={"cantidad_vendida": "Unidades", "platillo": "Platillo"})
        fig2.update_layout(yaxis={'categoryorder':'total descending'}, height=400, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)
        
        st.warning("Recomendación: Crear combos o promociones para estos productos.")

    with tab3:
        st.subheader("Comparativa de Ventas por Sucursal")
        df_sucursales = analisis_ventas.comparativa_sucursales()
        
        if not df_sucursales.empty:
            fig3 = px.imshow(df_sucursales, text_auto=True, aspect="auto", 
                             color_continuous_scale="Blues", 
                             labels=dict(x="Sucursal", y="Platillo", color="Ventas"))
            fig3.update_layout(height=500, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig3, use_container_width=True)
            st.info("Análisis: El color oscuro indica mayor venta del producto en esa sucursal.")
        else:
            st.info("No hay datos suficientes para comparar.")

    with tab4:
        st.subheader("Tendencias por Temporada")
        df_temp = analisis_ventas.ventas_por_temporada()
        
        if not df_temp.empty:
            top_10_global = df_global.head(10)["platillo"].tolist()
            df_temp_top = df_temp.loc[df_temp.index.isin(top_10_global)]
            
            if not df_temp_top.empty:
                fig4 = px.bar(df_temp_top.reset_index(), x="platillo", y=df_temp_top.columns.tolist(), 
                              barmode="group", 
                              color_discrete_sequence=["#1B4D3E", "#5CBF60", "#A0AEC0"])
                fig4.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig4, use_container_width=True)
                st.success("Recomendación: Ajustar el menú según la temporada.")
        else:
            st.info("No hay datos suficientes.")