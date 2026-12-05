import streamlit as st
import pandas as pd
from logica import tps, rutas

def render():
    st.title("👥 Administración de Empleados")
    st.caption("Módulo de gestión de personal (Roles y Altas).")
    
    # Cargamos o creamos el DataFrame
    ruta_emp = rutas.DATOS / "empleados.csv"
    if ruta_emp.exists():
        empleados = pd.read_csv(ruta_emp)
    else:
        empleados = pd.DataFrame(columns=["id", "nombre", "puesto", "turno", "estatus"])
        empleados.to_csv(ruta_emp, index=False)

    st.subheader("Plantilla de Personal Actual")
    st.dataframe(empleados, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    st.subheader("Alta de Nuevo Empleado")
    
    with st.form("form_empleado", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nuevo_id = st.text_input("ID (ej. EMP05)")
            nuevo_nombre = st.text_input("Nombre completo")
        with col2:
            nuevo_puesto = st.selectbox("Puesto", ["Mesero", "Cajero", "Cocinero", "Capitán de Meseros", "Gerente"])
            nuevo_turno = st.selectbox("Turno", ["Matutino", "Vespertino"])
            
        guardar = st.form_submit_button(" Guardar Empleado", type="primary")
        
        if guardar:
            if not nuevo_id or not nuevo_nombre:
                st.error("El ID y el nombre son obligatorios.")
            elif nuevo_id in empleados["id"].values:
                st.error("Ese ID ya existe.")
            else:
                nuevo_df = pd.DataFrame([{
                    "id": nuevo_id, "nombre": nuevo_nombre, 
                    "puesto": nuevo_puesto, "turno": nuevo_turno, "estatus": "Activo"
                }])
                empleados = pd.concat([empleados, nuevo_df], ignore_index=True)
                empleados.to_csv(ruta_emp, index=False)
                st.success("Empleado agregado correctamente.")
                st.rerun()