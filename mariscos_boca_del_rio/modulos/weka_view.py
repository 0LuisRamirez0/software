import streamlit as st
import weka.core.jvm as jvm
from logica.weka_analisis import ejecutar_analisis_weka

def render():
    st.title("Minería de Datos (Weka)")
    st.caption("Análisis predictivo y descubrimiento de patrones de consumo mediante el algoritmo Apriori.")
    
    st.info("""
    **Metodología:**
    El sistema analiza el historial de tickets en la base de datos para identificar qué platillos se consumen juntos. 
    Esto permite diseñar estrategias de venta cruzada (combos) y optimizar la sugerencia de los meseros.
    """)
    
    if st.button("Ejecutar Análisis de Patrones", type="primary", use_container_width=True):
        with st.spinner("Procesando datos con Weka (Java)..."):
            try:
                if not jvm.started:
                    jvm.start()
                
                resultado = ejecutar_analisis_weka()
                
                st.divider()
                st.subheader("Reporte de Asociaciones")
                
                if "Error" in resultado or "No hay" in resultado or "No se encontraron" in resultado:
                    st.warning(resultado)
                else:
                    st.success("Análisis completado con éxito.")
                    st.code(resultado, language="text")
                    
                    st.markdown("### Interpretación y Recomendaciones")
                    st.markdown("""
                    *   **Regla de Asociación (`Platillo A ==> Platillo B`):** Indica que si un cliente ordena el primer platillo, existe una alta probabilidad estadística de que también ordene el segundo.
                    *   **Confianza (`conf`):** Representa el porcentaje de veces que la regla se cumple (Ej. 0.8 significa un 80% de probabilidad).
                    
                    **Acción sugerida:** Capacitar al personal de meseros para que ofrezcan el segundo platillo como sugerencia cuando el cliente ordene el primero, o bien, crear un combo en el menú con un precio especial.
                    """)
                    
            except Exception as e:
                st.error(f"Error en el motor de análisis: {e}")