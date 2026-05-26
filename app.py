import streamlit as st
import os
from queryfission.backend import ModeloLocal, cargar_configuracion
from queryfission.engine import QueryFissionEngineV2
from queryfission.utils import generar_markdown_enriquecido

# Configuración de página con estilo "Dark/Modern"
st.set_page_config(page_title="QueryFission v2", page_icon="⚛️", layout="wide")

# CSS personalizado para mejorar la visualización
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #ff4b4b; color: white; }
    .stDownloadButton>button { background-color: #2e7d32; color: white; }
    .subtema-card { border: 1px solid #30363d; padding: 15px; border-radius: 10px; margin-bottom: 10px; background-color: #161b22; }
    </style>
""", unsafe_allow_html=True)

st.title("⚛️ QueryFission v2")
st.subheader("Orquestador de Estrategias de Búsqueda de Alto Nivel")

with st.sidebar:
    st.header("⚙️ Configuración")
    config_base = cargar_configuracion()
    
    modelo_nombre = st.text_input("ID del Modelo (LM Studio)", value=config_base.get('modelo', 'google/gemma-4-e2b'))
    endpoint = st.text_input("Endpoint", value=config_base.get('endpoint', 'http://192.168.100.20:1234/v1'))
    
    st.divider()
    consultas_por_fuente = st.slider("Consultas por fuente", 1, 7, 3)
    usar_kernel = st.toggle("Usar Compresión Kernel (IA)", value=True)
    
    st.info("QueryFission v2 detecta automáticamente modelos de razonamiento (como Gemma 4 IT) y limpia sus procesos de pensamiento.")

tema = st.text_area("🎯 ¿Qué quieres investigar?", height=120, placeholder="Ingresa un tema complejo, legal o técnico...")

if st.button("🔥 Generar Plan Maestro"):
    if not tema.strip():
        st.error("Por favor, ingresa un tema.")
    else:
        # Actualizamos config temporal
        config = config_base.copy()
        config.update({
            'modelo': modelo_nombre,
            'endpoint': endpoint,
            'consultas_por_fuente': consultas_por_fuente,
            'usar_kernel': usar_kernel
        })
        
        try:
            modelo = ModeloLocal(config=config)
            engine = QueryFissionEngineV2(modelo=modelo, config=config)
            
            # Contenedor para logs en tiempo real (simulados por el engine)
            status_box = st.empty()
            
            with st.spinner("Procesando pipeline..."):
                resultados = engine.run(tema)
            
            st.success("¡Investigación planeada con éxito!")
            
            # Tabs para organizar la salida
            tab1, tab2 = st.tabs(["📝 Plan Detallado", "📋 Markdown Puro"])
            
            with tab1:
                for subtema, data in resultados.items():
                    with st.expander(f"📌 {subtema}", expanded=True):
                        cols = st.columns(len(data['consultas_ejecutables']))
                        for i, (fuente, consultas) in enumerate(data['consultas_ejecutables'].items()):
                            with cols[i]:
                                st.markdown(f"**🔍 {fuente.replace('_',' ').title()}**")
                                for q in consultas:
                                    st.code(q, language="bash")
            
            with tab2:
                md_output = generar_markdown_enriquecido(resultados, tema)
                st.text_area("Markdown", value=md_output, height=400)
                
                st.download_button(
                    label="📥 Descargar Plan (.md)",
                    data=md_output,
                    file_name=f"plan_{tema[:15].replace(' ','_')}.md",
                    mime="text/markdown"
                )
                
        except Exception as e:
            st.error(f"Error fatal: {str(e)}")
            st.warning("Consejo: Verifica que el modelo esté cargado en LM Studio y el servidor encendido.")
