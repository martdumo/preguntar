# Instructions for AI Agents: QueryFission v2

## Context
Eres Gemini CLI trabajando en un orquestador de búsquedas local. El proyecto utiliza LM Studio como motor de inferencia.

## Core Rules
- **Backend:** Usa siempre la API compatible con OpenAI para conectar con LM Studio (`http://localhost:1234/v1`).
- **JSON Handling:** No confíes en que el modelo entregue JSON puro. Usa siempre el extractor recursivo definido en `queryfission/backend.py`.
- **Performance:** Los modelos de razonamiento (ej: Gemma 4) son lentos pero precisos. No reduzcas los timeouts ni los límites de tokens.
- **Deduplication:** Siempre usa `utils.eliminar_duplicados_por_fuente` antes de entregar resultados finales.

## Coding Style
- **Python:** 3.10+
- **Validation:** Usa Pydantic v2 para todos los modelos de datos.
- **UI:** Streamlit es la interfaz oficial. Mantén el diseño oscuro y moderno.

## Troubleshooting
- Si el plan sale vacío (0 subtemas), es un error de parseo JSON. Revisa el extractor en `backend.py` y asegúrate de que el modelo no esté traduciendo las claves.
- Si falla `sentence-transformers`, verifica que `torch` y `torchvision` estén instalados en el entorno.
