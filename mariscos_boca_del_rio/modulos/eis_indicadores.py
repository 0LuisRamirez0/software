import streamlit as st
import plotly.express as px
from logica import eis


def render():
    st.title("Indicadores — Sistema de Información para Ejecutivos (EIS)")
    st.caption(
        "indicadores graficos de las ventas en las 3 sucursales. "
    )

    datos = eis.cargar_datos_almacen()
    
    if not datos:
        st.warning(" El almacén está vacío. carga los datos desde el módulo de Almacén (ETL/DW) para generar los indicadores.")
        return

    fact = datos["fact"]
    dim_sucursal = datos["dim_sucursal"]
    dim_platillo = datos["dim_platillo"]

    col_f1, col_f2, col_f3 = st.columns([1, 1, 3])
    with col_f1:
        st.selectbox("Año", ["Todos", "2025"], disabled=True)
    with col_f2:
        st.button("🔄 Actualizar")

    kpis = eis.calcular_kpis(fact)
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Ventas", f"${kpis['ventas']:,.2f}")
    c2.metric("Utilidad", f"${kpis['utilidad']:,.2f}")
    c3.metric("Margen %", f"{kpis['margen_pct']:.1f}%")
    c4.metric("Cuentas", f"{kpis['cuentas']:,}")
    c5.metric("Ticket prom.", f"${kpis['ticket_promedio']:,.2f}")
    c6.metric("Cumpl. meta", f"{kpis['cumplimiento']:.1f}%")

    st.markdown("---")

    df_sucursal = eis.ventas_por_sucursal(fact, dim_sucursal)
    
    st.subheader("Ventas por sucursal (etiqueta = margen %)")
    if not df_sucursal.empty:
        max_margen = df_sucursal["margen_pct"].max()
        min_margen = df_sucursal["margen_pct"].min()

        def asignar_color(margen):
            if margen == max_margen: return "#2ecc71"  # Verde
            if margen == min_margen: return "#e67e22"  # Naranja
            return "#1f4e8c"                           # Azul

        df_sucursal["color"] = df_sucursal["margen_pct"].apply(asignar_color)
        
        fig = px.bar(
            df_sucursal, 
            x="ventas", 
            y="nombre", 
            orientation="h",
            text=df_sucursal["margen_pct"].astype(str) + "%",
            color="color",
            color_discrete_map="identity"
        )
        fig.update_layout(showlegend=False, height=300, margin=dict(l=0, r=0, t=0, b=0))
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            f"<span style='color:#2ecc71; font-size:20px;'>■</span> mayor margen ({max_margen}%) &nbsp;&nbsp;&nbsp;"
            f"<span style='color:#e67e22; font-size:20px;'>■</span> menor margen ({min_margen}%)",
            unsafe_allow_html=True
        )

    st.markdown("---")
    df_participacion = eis.participacion_por_sucursal(fact, dim_sucursal)
    
    col_anillo, col_linea = st.columns(2)

    with col_anillo:
        st.subheader("Participación de Ventas")
        if not df_participacion.empty:
            fig_pie = px.pie(
                df_participacion, 
                values="importe", 
                names="nombre", 
                hole=0.5,
                color_discrete_sequence=px.colors.sequential.Blues_r
            )
            fig_pie.update_traces(textinfo='percent+label')
            fig_pie.update_layout(showlegend=False, height=320, margin=dict(l=0, r=0, t=20, b=0))
            st.plotly_chart(fig_pie, use_container_width=True)

    with col_linea:
        st.subheader("Evolución Diaria (Sucursal)")
        if not df_participacion.empty:
            sucursal_linea = st.selectbox(
                "Sucursal a analizar:", 
                df_participacion["nombre"].tolist(),
                key="sb_linea"
            )
            suc_id_linea = int(df_participacion.loc[df_participacion["nombre"] == sucursal_linea, "sucursal_id"].iloc[0])
            
            df_dias = eis.ventas_diarias(fact, suc_id_linea)
            
            if not df_dias.empty:
                fig_line = px.line(
                    df_dias, 
                    x="fecha", 
                    y="importe", 
                    markers=True,
                    color="estatus_dia",
                    color_discrete_map={
                        "Buen día (≥ promedio)": "#2ecc71", # Verde
                        "Bajo promedio": "#e74c3c"          # Rojo
                    }
                )
                fig_line.update_layout(
                    height=280, 
                    margin=dict(l=0, r=0, t=10, b=0),
                    legend_title_text="",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                fig_line.update_xaxes(title=None)
                fig_line.update_yaxes(title="Ventas ($)")
                st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("---")

    col_tabla_izq, col_tabla_der = st.columns(2)

    with col_tabla_izq:
        st.subheader("Resumen por sucursal")
        if not df_sucursal.empty:
            df_mostrar = df_sucursal[["nombre", "ventas", "utilidad", "margen_pct"]].rename(columns={
                "nombre": "Sucursal", "ventas": "Ventas", "utilidad": "Utilidad", "margen_pct": "Margen %"
            })
            st.dataframe(df_mostrar, use_container_width=True, hide_index=True, height=280)

    with col_tabla_der:
        st.subheader("Desglose por Categoría")
        if not df_sucursal.empty:
            sucursal_sel = st.selectbox(
                "Selecciona sucursal para ver categorías:",
                df_sucursal["nombre"].tolist(),
                key="sb_tabla_cat"
            )
            suc_id = int(df_sucursal.loc[df_sucursal["nombre"] == sucursal_sel, "sucursal_id"].iloc[0])
            
            df_cat = eis.ventas_por_categoria(fact, dim_platillo, suc_id)
            if not df_cat.empty:
                df_cat_mostrar = df_cat[["categoria", "ventas", "margen_pct"]].rename(columns={
                    "categoria": "Categoría", "ventas": "Ventas", "margen_pct": "Margen %"
                })
                st.dataframe(df_cat_mostrar, use_container_width=True, hide_index=True, height=240)