import streamlit as st
import pandas as pd
from logica import tps

def render():
    st.title("Gestión de Personal")
    st.caption("Administración de la plantilla de empleados asignados a cada sucursal.")
    
    empleados = tps.cargar_empleados()
    sucursales = tps.cargar_sucursales()
    
    col_titulo, col_btn = st.columns([4, 1])
    with col_btn:
        if st.button("Actualizar Datos", use_container_width=True, key="refresh_emp"):
            st.rerun()

    if empleados.empty:
        st.info("No hay empleados registrados en la base de datos.")
    else:
        st.subheader("Directorio de Personal")
        
        df_mostrar = empleados[["id", "nombre", "puesto", "turno", "estatus", "sucursal"]].rename(columns={
            "id": "Clave", "nombre": "Nombre Completo", "puesto": "Puesto", 
            "turno": "Turno", "estatus": "Estado", "sucursal": "Sucursal Asignada"
        })
        st.dataframe(df_mostrar, use_container_width=True, hide_index=True)
    
    st.divider()
    
    st.subheader("Registrar Nuevo Empleado")
    
    with st.form("form_empleado", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            nuevo_id = st.text_input("Clave de Empleado (Ej. EMP05)")
            nuevo_nombre = st.text_input("Nombre Completo")
        
        with col2:
            nuevo_puesto = st.selectbox("Puesto", ["Mesero", "Cajero", "Cocinero", "Capitán de Meseros", "Gerente"])
            nuevo_turno = st.selectbox("Turno", ["Matutino", "Vespertino"])
        
        with col3:
            if not sucursales.empty:
                sucursal_nombre = st.selectbox("Sucursal Asignada", sucursales["nombre"].tolist())
                sucursal_id = int(sucursales.loc[sucursales["nombre"] == sucursal_nombre, "id"].iloc[0])
            else:
                st.warning("No hay sucursales registradas.")
                sucursal_id = 1
            
        guardar = st.form_submit_button("Guardar Registro", type="primary", use_container_width=True)
        
        if guardar:
            if not nuevo_id or not nuevo_nombre:
                st.error("Los campos Clave y Nombre son obligatorios.")
            elif not empleados.empty and nuevo_id in empleados["id"].values:
                st.warning("La clave de empleado ya existe en el sistema.")
            else:
                exito = tps.agregar_empleado(nuevo_id, nuevo_nombre, nuevo_puesto, nuevo_turno, sucursal_id)
                if exito:
                    st.success(f"Empleado {nuevo_nombre} registrado correctamente.")
                    st.rerun()
                else:
                    st.error("Error al guardar el registro en la Base de Datos.")