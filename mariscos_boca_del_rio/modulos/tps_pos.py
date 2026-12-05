"""Módulo Caja (TPS) — Punto de venta y registro de comandas."""
import streamlit as st
import pandas as pd
from datetime import date
from logica import tps

def render():
    st.title("Caja y Punto de Venta")
    st.caption("sistema de control y registro de ventas.")

    tab_pos, tab_tickets, tab_catalogo = st.tabs([
        "registro de ventas", "Tickets Registrados", "Catálogo de Platillos"
    ])

    with tab_pos:
        _render_punto_de_venta()
    with tab_tickets:
        _render_tickets_registrados()
    with tab_catalogo:
        _render_catalogo()

def _render_punto_de_venta():
    if "ticket_actual" not in st.session_state:
        st.session_state.ticket_actual = []

    sucursales = tps.cargar_sucursales()
    categorias = tps.cargar_categorias()
    platillos = tps.cargar_platillos()

    if sucursales.empty or platillos.empty:
        st.error("Error: Faltan datos en la Base de Datos (Sucursales o Platillos).")
        return

    col_izq, col_der = st.columns([1, 2])

    with col_izq:
        st.subheader("Datos generales del Ticket")
        
        sucursal_nombre = st.selectbox("Sucursal", sucursales["nombre"].tolist(), key="pos_sucursal")
        sucursal_id = int(sucursales.loc[sucursales["nombre"] == sucursal_nombre, "id"].iloc[0])
        
        mesa = st.number_input("Número de Mesa", min_value=1, max_value=30, value=1, step=1, key="pos_mesa")
        
        meseros = tps.cargar_meseros_por_sucursal(sucursal_id)
        
        if meseros.empty:
            st.warning("No hay meseros activos en esta sucursal. Registre personal en el módulo de Empleados.")
            mesero_nombre = None
            mesero_id = None
        else:
            mesero_nombre = st.selectbox("Mesero Asignado", meseros["nombre"].tolist(), key="pos_mesero")
            mesero_id = meseros.loc[meseros["nombre"] == mesero_nombre, "id"].iloc[0]

        st.divider()
        st.subheader("Agregar Platillo")

        categoria_nombre = st.selectbox("Categoría", categorias["nombre"].tolist(), key="pos_categoria")
        
        etiquetas = platillos.apply(lambda r: f"{r['clave']} - {r['nombre']} (${r['precio']:.2f})", axis=1).tolist()
        platillo_sel = st.selectbox("Platillo", etiquetas, key="pos_platillo")
        clave_sel = platillo_sel.split(" - ")[0]
        platillo_row = platillos[platillos["clave"] == clave_sel].iloc[0]

        cantidad = st.number_input("Cantidad", min_value=1, max_value=50, value=1, step=1, key="pos_cantidad")

        if st.button("Añadir al Ticket", use_container_width=True, disabled=not mesero_nombre, key="btn_agregar"):
            st.session_state.ticket_actual.append({
                "platillo_clave": platillo_row["clave"], "nombre": platillo_row["nombre"],
                "cantidad": int(cantidad), "precio": float(platillo_row["precio"]),
                "importe": round(int(cantidad) * float(platillo_row["precio"]), 2),
            })
            st.rerun()

        st.divider()
        if st.button("Simular Día de Ventas", use_container_width=True, type="secondary", key="btn_simular"):
            with st.spinner("Generando ventas..."):
                if tps.simular_dia_ventas(sucursal_id):
                    st.success("Ventas generadas correctamente.")
                    st.rerun()
                else:
                    st.error("Error: Faltan meseros o platillos para simular.")

    with col_der:
        st.subheader("Resumen del Ticket")
        if mesero_nombre:
            st.caption(f"**{sucursal_nombre}** | Mesa {mesa} | Mesero: {mesero_nombre}")

        if st.session_state.ticket_actual:
            df_ticket = pd.DataFrame(st.session_state.ticket_actual)
            df_mostrar = df_ticket[["nombre", "cantidad", "precio", "importe"]].rename(
                columns={"nombre": "Producto", "cantidad": "Cant.", "precio": "Precio", "importe": "Importe"}
            )
            st.dataframe(df_mostrar, use_container_width=True, hide_index=True)
            total = df_ticket["importe"].sum()
            
            st.markdown(f"<h3 style='text-align:right; color:#5CBF60;'>Total a Pagar: ${total:,.2f}</h3>", unsafe_allow_html=True)
        else:
            st.info("El ticket está vacío. Añada platillos para comenzar.")

        st.divider()
        col_b1, col_b2, col_b3 = st.columns(3)

        with col_b1:
            if st.button("Eliminar Último", use_container_width=True, disabled=not st.session_state.ticket_actual):
                st.session_state.ticket_actual.pop()
                st.rerun()
        with col_b2:
            if st.button("Limpiar Ticket", use_container_width=True, disabled=not st.session_state.ticket_actual):
                st.session_state.ticket_actual = []
                st.rerun()
        with col_b3:
            cobrar = st.button("Cobrar y Registrar", use_container_width=True, type="primary", disabled=not st.session_state.ticket_actual or not mesero_nombre)

        if cobrar:
            exito, resultado = tps.cobrar_ticket(
                sucursal_id=sucursal_id, mesa=int(mesa), mesero_id=mesero_id,
                renglones=[{"platillo_clave": r["platillo_clave"], "cantidad": r["cantidad"], "precio": r["precio"]} for r in st.session_state.ticket_actual]
            )
            if exito:
                st.success(f"Ticket {resultado} registrado en la Base de Datos.")
                st.session_state.ticket_actual = []
                st.rerun()
            else:
                st.error(f"Error al registrar: {resultado}")

def _render_tickets_registrados():
    st.subheader("Historial de Tickets")
    
    tickets = tps.cargar_tickets()
    detalle = tps.cargar_detalle()
    sucursales = tps.cargar_sucursales()
    meseros = tps.cargar_meseros()

    if tickets.empty:
        st.info("No hay tickets registrados en el sistema.")
        return

    # Cruzar datos
    tickets_mostrar = tickets.copy()
    tickets_mostrar = tickets_mostrar.merge(sucursales[["id", "nombre"]], left_on="sucursal_id", right_on="id", how="left").rename(columns={"nombre": "sucursal"})
    tickets_mostrar = tickets_mostrar.merge(meseros[["id", "nombre"]], left_on="mesero_id", right_on="id", how="left").rename(columns={"nombre": "mesero"})
    tickets_mostrar = tickets_mostrar.drop(columns=["id_x", "id_y"], errors="ignore")

    busqueda = st.text_input("Buscar por folio, fecha o sucursal", key="tk_busqueda")
    solo_canceladas = st.checkbox("Mostrar solo canceladas", key="tk_solo_cancel")

    df_filtrado = tickets_mostrar.copy()
    if busqueda:
        mask = (
            df_filtrado["folio"].astype(str).str.contains(busqueda, case=False, na=False) |
            df_filtrado["fecha"].astype(str).str.contains(busqueda, case=False, na=False) |
            df_filtrado["sucursal"].astype(str).str.contains(busqueda, case=False, na=False)
        )
        df_filtrado = df_filtrado[mask]

    if solo_canceladas:
        df_filtrado = df_filtrado[df_filtrado["status"] == "Cancelada"]

    columnas_tabla = ["folio", "fecha", "hora", "sucursal", "mesa", "mesero", "total", "status"]
    columnas_tabla = [c for c in columnas_tabla if c in df_filtrado.columns]
    
    if 'hora' in df_filtrado.columns:
        df_filtrado['hora'] = df_filtrado['hora'].astype(str).str.replace('0 days ', '', regex=False)
    
    st.dataframe(df_filtrado[columnas_tabla].rename(columns={"folio": "Ticket", "fecha": "Fecha", "hora": "Hora", "sucursal": "Sucursal", "mesa": "Mesa", "mesero": "Mesero", "total": "Total", "status": "Estado"}), use_container_width=True, hide_index=True, height=300)

    st.divider()
    st.subheader("Detalle del Ticket")
    folios = df_filtrado["folio"].tolist()
    
    if folios:
        folio_sel = st.selectbox("Seleccione un Ticket para ver el detalle", folios, key="tk_folio_sel")
        tk = tickets_mostrar[tickets_mostrar["folio"] == folio_sel].iloc[0]

        fecha_limpia = str(tk['fecha']).split(' ')[0] 
        
        col_info1, col_info2, col_info3 = st.columns(3)
        
        fecha_str = str(tk['fecha']).split(' ')[0]
        hora_str = str(tk['hora'])
        
        with col_info1:
            st.markdown("**Fecha**")
            hora_str = str(tk['hora']).replace("0 days ", "")
            st.markdown(f"### {fecha_str} {hora_str}")
            
        with col_info2:
            st.metric("Mesa", tk["mesa"])
            
        with col_info3:
            st.metric("Total", f"${tk['total']:,.2f}")
        
        det_tk = detalle[detalle["folio"] == folio_sel].copy()
        if not det_tk.empty:
            platillos = tps.cargar_platillos()
            det_tk = det_tk.merge(platillos[["clave", "nombre"]], left_on="platillo_clave", right_on="clave", how="left")
            st.dataframe(det_tk[["renglon", "nombre", "cantidad", "precio", "importe"]], use_container_width=True, hide_index=True)
        
        if tk["status"] == "Activa":
            motivo = st.text_input("Motivo de cancelación", key="tk_motivo")
            if st.button("Cancelar Ticket", type="secondary"):
                if not motivo.strip():
                    st.warning("Debe indicar un motivo de cancelación.")
                else:
                    if tps.cancelar_ticket(folio_sel, motivo.strip()):
                        st.success(f"Ticket {folio_sel} cancelado correctamente.")
                        st.rerun()

def _render_catalogo():
    st.subheader("Catálogo de Platillos")
    platillos = tps.cargar_platillos()
    
    if platillos.empty:
        st.info("No hay platillos registrados en la Base de Datos.")
    else:
        st.dataframe(platillos[["clave", "nombre", "precio", "costo", "estatus"]], use_container_width=True, hide_index=True)
        
        st.divider()
        st.subheader("Administrar Platillo")
        
        col_sel, col_b1 = st.columns([3, 1])
        with col_sel:
            opciones = platillos["clave"] + " - " + platillos["nombre"]
            seleccion = st.selectbox("Seleccione un platillo", opciones.tolist(), key="cat_sel")
            clave_sel = seleccion.split(" - ")[0]
            
        estatus_actual = platillos.loc[platillos["clave"] == clave_sel, "estatus"].iloc[0]
        
        with col_b1:
            if estatus_actual == "Activo":
                if st.button("Dar de Baja", key="btn_baja", use_container_width=True):
                    if tps.cambiar_estatus_platillo(clave_sel, "Inactivo"):
                        st.success("Platillo dado de baja.")
                        st.rerun()
            else:
                if st.button("Reactivar", key="btn_alta", use_container_width=True):
                    if tps.cambiar_estatus_platillo(clave_sel, "Activo"):
                        st.success("Platillo reactivado.")
                        st.rerun()

    st.divider()
    st.subheader("Registrar Nuevo Producto")
    with st.form("form_nuevo_platillo", clear_on_submit=True):
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            nueva_clave = st.text_input("Clave (Ej. P24)")
            nuevo_nombre = st.text_input("Nombre del Platillo")
        with col_f2:
            nuevo_precio = st.number_input("Precio de Venta", min_value=0.0, step=10.0)
            nuevo_costo = st.number_input("Costo de Producción", min_value=0.0, step=10.0)
            
        guardar = st.form_submit_button("Guardar Producto", use_container_width=True)
        
        if guardar:
            if not nueva_clave or not nuevo_nombre:
                st.warning("La clave y el nombre son obligatorios.")
            elif nuevo_precio <= nuevo_costo:
                st.warning("El precio debe ser mayor al costo.")
            else:
                exito, msj = tps.agregar_platillo(nueva_clave.upper(), nuevo_nombre, float(nuevo_precio), float(nuevo_costo))
                if exito:
                    st.success(msj)
                    st.rerun()
                else:
                    st.error(msj)