import streamlit as st
import warnings
import os
from logica import db
from modulos import inicio, tps_pos, etl_dw, eis_indicadores, dss_decision, empleados, weka_view, analisis_gerencia

# Silenciar warnings
warnings.filterwarnings("ignore")

# 1. CONFIGURACIÓN DE PÁGINA
st.set_page_config(
    page_title="Mariscos Boca del Río",
    page_icon="logo.png" if os.path.exists("logo.png") else "🐟",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. ESTILOS CSS (Diseño Corporativo Verde)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap');
    #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;} .stDeployButton {display:none;}
    .stApp { background-color: #0E1117; font-family: 'Montserrat', sans-serif; }
    h1, h2, h3, h4 { font-family: 'Montserrat', sans-serif !important; color: #FFFFFF !important; font-weight: 700; }
    
    div[data-testid="metric-container"] {
        background-color: #1E232F; border-radius: 10px; padding: 15px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.5); border-left: 6px solid #5CBF60;
    }
    div[data-testid="metric-container"] label { color: #A0AEC0 !important; font-weight: 600; font-size: 13px; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] { color: #FFFFFF !important; font-weight: bold; }
    
    .stButton > button {
        background-color: #1B4D3E; color: white; border-radius: 8px;
        border: 1px solid #2E8B57; font-weight: 600; transition: all 0.3s ease;
    }
    .stButton > button:hover { background-color: #5CBF60; color: white; transform: translateY(-2px); }
    
    .stTabs [data-baseweb="tab-list"] { gap: 10px; border-bottom: 1px solid #2D3748; }
    .stTabs [data-baseweb="tab"] { color: #A0AEC0; font-weight: 600; }
    .stTabs [aria-selected="true"] { background-color: #1B4D3E !important; color: white !important; border-radius: 8px 8px 0px 0px; }
    
    [data-testid="stForm"], .stPopover > div { background-color: #1E232F !important; border: 1px solid #2D3748; border-radius: 10px; }
    .block-container { padding-top: 2rem !important; max-width: 95%; }
</style>
""", unsafe_allow_html=True)

# 3. USUARIOS
USUARIOS = {
    "desarrollador": {"password": "root", "rol": "Desarrollador", "nombre": "Luis Ramirez"},
    "gerente": {"password": "123", "rol": "Gerente", "nombre": "Carlos hernández"},
    "cajero": {"password": "12345", "rol": "Cajero", "nombre": "Laura Lopez"}
}

def cerrar_sesion():
    st.session_state.autenticado = False
    st.session_state.usuario = ""
    st.session_state.rol = ""
    st.session_state.nombre = ""
    st.rerun()

# 4. CONTROL DE SESIÓN
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        if os.path.exists("logo.png"):
            st.image("logo.png", use_container_width=True)
        else:
            st.markdown("<h1 style='text-align: center;'>Mariscos Boca del Río</h1>", unsafe_allow_html=True)
            
        st.markdown("<p style='text-align: center; color: #A0AEC0; font-size: 16px;'>Sistema de Toma de Decisiones</p>", unsafe_allow_html=True)
        
        with st.container():
            with st.form("login_form"):
                st.markdown("<h4 style='text-align: center;'>Iniciar Sesión</h4>", unsafe_allow_html=True)
                usuario = st.text_input("Usuario", placeholder="username")
                password = st.text_input("Contraseña", type="password", placeholder="password")
                entrar = st.form_submit_button("Acceder al Sistema", use_container_width=True, type="primary")
                
                if entrar:
                    if usuario in USUARIOS and USUARIOS[usuario]["password"] == password:
                        st.session_state.autenticado = True
                        st.session_state.usuario = usuario
                        st.session_state.rol = USUARIOS[usuario]["rol"]
                        st.session_state.nombre = USUARIOS[usuario]["nombre"]
                        st.rerun()
                    else:
                        st.error("Credenciales incorrectas. Verifique su usuario y contraseña.")
    st.stop()

# 5. MENÚ SUPERIOR
opciones_menu = []
if st.session_state.rol == "Desarrollador":
    opciones_menu = ["Inicio", "Caja (TPS)", "Almacén (ETL/DW)", "Indicadores (EIS)", "Decisión (DSS)", "Empleados", "Weka (Minería)", "Análisis Gerencial"]
elif st.session_state.rol == "Gerente":
    opciones_menu = ["Inicio", "Almacén (ETL/DW)", "Indicadores (EIS)", "Decisión (DSS)", "Empleados", "Análisis Gerencial"]
elif st.session_state.rol == "Cajero":
    opciones_menu = ["Inicio", "Caja (TPS)"]

st.markdown("---")
col_logo, col_menu, col_reload, col_db, col_user, col_logout = st.columns([2.5, 1.5, 1, 1, 1.5, 1])

with col_logo:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=150)
    else:
        st.markdown("### Mariscos Boca del Río")

with col_menu:
    with st.popover("Módulos del Sistema", use_container_width=True):
        opcion = st.radio("Navegación", opciones_menu, label_visibility="collapsed")

with col_reload:
    if st.button("Recargar", use_container_width=True):
        st.rerun()

with col_db:
    if st.button("Estado BD", use_container_width=True):
        try:
            if db.verificar_conexion():
                st.toast("Conexión a MySQL establecida correctamente.", icon="✅")
            else:
                st.toast("Error de conexión con la base de datos.", icon="❌")
        except Exception as e:
            st.error(f"Error: {e}")

with col_user:
    st.markdown(f"<div style='text-align: center; margin-top: 10px; color:#E0E0E0;'><b>{st.session_state.nombre}</b></div>", unsafe_allow_html=True)

with col_logout:
    if st.button("Salir", use_container_width=True):
        cerrar_sesion()

st.markdown("---")

# 6. ENRUTAMIENTO (Sin emojis en el menú, para evitar fallos)
if opcion == "Inicio":
    inicio.render()
elif opcion == "Caja (TPS)":
    tps_pos.render()
elif opcion == "Almacén (ETL/DW)":
    etl_dw.render()
elif opcion == "Indicadores (EIS)":
    eis_indicadores.render()
elif opcion == "Decisión (DSS)":
    dss_decision.render()
elif opcion == "Empleados":
    empleados.render()
elif opcion == "Weka (Minería)":
    weka_view.render()
elif opcion == "Análisis Gerencial":
    analisis_gerencia.render()