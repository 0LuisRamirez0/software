"""Módulo Almacén — ETL y Data Warehouse."""
import streamlit as st
import graphviz
from logica import etl, db

def render():
    st.title("Almacén de Datos (ETL y Data Warehouse)")
    st.caption(
        "conexion a MySQL, extracción de datosde las tablas."
        "valida la informacion guardada y sus registros previos."
    )

    tab_etl, tab_esquema = st.tabs(["Monitoreo ETL", "Modelo Estrella"])

    with tab_etl:
        st.subheader("Estado de la Conexión y Carga")

        if db.verificar_conexion():
            st.success("Conexión establecida con la base de datos MySQL.")
            
            df_hechos = etl.obtener_data_hechos()
            if not df_hechos.empty:
                st.info(f"Actualmente hay {len(df_hechos)} registros de ventas procesados y listos para el análisis.")
            else:
                st.warning("No hay ventas registradas. Ingrese comandas en el módulo de Caja para generar datos.")
        else:
            st.error("Fallo en la conexión a MySQL. Verifique las credenciales en la configuración.")

        st.divider()
        st.subheader("Log del Proceso")
        st.code(
            "1. Conectando a MySQL (mariscos_boca_rio)...\n"
            "2. Ejecutando JOIN entre tickets, ticket_detalle y platillos...\n"
            "3. Filtrando tickets con estado 'Cancelada'...\n"
            "4. Calculando margen de utilidad (importe - costo)...\n"
            "Proceso completado. Datos disponibles para el módulo EIS."
        )

    with tab_esquema:
        st.subheader("Esquema Estrella")
        st.markdown(
            "El modelo relacional se organiza en una tabla central de **Hechos** (ventas) "
            "y tablas de **Dimensiones** (contexto de la venta). Esto optimiza las consultas analíticas."
        )

        dot = graphviz.Digraph(comment='Esquema Estrella', format='png')
        dot.attr(rankdir='LR', size='10,6', bgcolor='transparent')
        
        dot.attr('node', shape='box', style='filled,rounded', fontname='Helvetica', fontsize='12')
        
        dot.node('fact', 'FACT_VENTAS\n\nfolio (PK)\nfecha\nsucursal_id (FK)\nmesero_id (FK)\nplatillo_clave (FK)\ncantidad\nimporte\ncosto_total\nmargen', 
                 fillcolor='#1B4D3E', fontcolor='white', penwidth='2', shape='box3d')
        
        dot.node('platillo', 'DIM_PLATILLO\n\nclave (PK)\nnombre\nprecio\ncosto', fillcolor='#E0E0E0')
        dot.node('fecha', 'DIM_FECHA\n\nfecha (PK)\nanio\nmes\ndia', fillcolor='#E0E0E0')
        dot.node('sucursal', 'DIM_SUCURSAL\n\nid (PK)\nnombre\nciudad', fillcolor='#E0E0E0')
        dot.node('mesero', 'DIM_MESERO\n\nid (PK)\nnombre\nturno', fillcolor='#E0E0E0')
        dot.edge('fact', 'platillo', label=' platillo_clave', dir='back', color='#5CBF60', penwidth='2', fontsize='10')
        dot.edge('fact', 'fecha', label=' fecha', dir='back', color='#5CBF60', penwidth='2', fontsize='10')
        dot.edge('fact', 'sucursal', label=' sucursal_id', dir='back', color='#5CBF60', penwidth='2', fontsize='10')
        dot.edge('fact', 'mesero', label=' mesero_id', dir='back', color='#5CBF60', penwidth='2', fontsize='10')

        st.graphviz_chart(dot)