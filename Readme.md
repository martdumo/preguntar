# QueryFission v2 – Orquestador de Búsquedas Inteligente

QueryFission v2 es una herramienta avanzada que transforma un tema de investigación complejo en una estrategia de búsqueda multifuente estructurada. Utiliza Modelos de Lenguaje Locales (LLMs) para descomponer problemas, enrutar subtemas a las fuentes más adecuadas y generar consultas optimizadas con operadores avanzados.

## 🚀 Características Principales

- **Ejecución 100% Local:** Optimizado para **LM Studio** (puerto default 1234) usando modelos de razonamiento (ej: Gemma 4).
- **Compresión Kernel:** Destila temas complejos en sus conceptos técnicos esenciales para evitar el ruido.
- **Enrutamiento Contextual:** Clasifica inteligentemente cada subtema para buscar en Wikipedia, Google Académico, Jurisprudencia, Foros Técnicos o Datos Oficiales.
- **Extractor de JSON Indestructible:** Motor de búsqueda recursiva que extrae datos válidos ignorando el "ruido" de los modelos de razonamiento.
- **Interfaz Web Moderna:** Aplicación Streamlit con diseño oscuro, visualización por tabs y exportación a Markdown.
- **Deduplicación Semántica:** Elimina consultas redundantes mediante similitud de embeddings (SentenceTransformers).

## 🛠️ Instalación

1. Clona el repositorio.
2. Crea un entorno virtual (Conda recomendado):
   ```bash
   conda create -n queryfission python=3.10
   conda activate queryfission
   ```
3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Asegúrate de tener **LM Studio** abierto con un modelo cargado (ej: `google/gemma-4-e2b`) y el servidor local activo en `http://localhost:1234`.

## 💻 Uso

### Interfaz Web (Recomendado)
```bash
streamlit run app.py
```

### Línea de Comandos (CLI)
```bash
python -m queryfission.cli "Tu tema de investigación aquí"
```

## ⚙️ Configuración

Puedes ajustar el comportamiento del sistema en `config.yaml`:
- `modelo`: ID del modelo en LM Studio.
- `endpoint`: URL del servidor de LM Studio (ej: `http://192.168.100.20:1234/v1`).
- `num_predict`: Límite de tokens (8192 recomendado para modelos de razonamiento).
- `umbral_deduplicacion`: Sensibilidad para eliminar consultas repetidas (0.92 default).

## 📂 Estructura del Proyecto

```text
queryfission/
├── backend.py    # Conexión con LM Studio y Extractor JSON
├── core.py       # Lógica de división, enrutamiento y reglas
├── engine.py     # Orquestador del pipeline
├── esquemas.py   # Modelos de validación Pydantic
└── utils.py      # Deduplicación y exportación Markdown
app.py            # Interfaz Streamlit
config.yaml       # Configuración global
```

---
*Desarrollado para investigadores, abogados y analistas técnicos que buscan precisión quirúrgica en sus búsquedas locales.*
