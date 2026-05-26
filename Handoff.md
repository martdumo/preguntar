# Project Handoff: QueryFission v2

## Current Status
El proyecto está completamente funcional y optimizado para ejecutarse con **LM Studio** como backend local. Se ha probado con éxito usando el modelo `google/gemma-4-e2b`.

## Key Technical Details
- **Backend Connector:** `queryfission/backend.py` contiene un extractor JSON ultra-robusto diseñado para modelos de razonamiento.
- **Dependency Alert:** El sistema requiere `torch` y `torchvision` para la deduplicación semántica (SentenceTransformers), incluso si no se usa visión.
- **Port Defaults:** El sistema busca LM Studio en el puerto `1234`. Esto es configurable en el archivo `config.yaml`.
- **Reasoning Tokens:** Los modelos de razonamiento gastan muchos tokens pensando. No reducir `num_predict` por debajo de 4096 para evitar errores de parseo.

## Upcoming Tasks / Roadmap
1.  **Integración con Buscadores:** Implementar la ejecución real de las consultas (SearXNG o Google API).
2.  **Manejo de PDF:** Añadir capacidad para leer documentos locales y generar kernels basados en archivos.
3.  **Memoria Local:** Implementar una base de datos vectorial (ChromaDB) para guardar resultados de búsquedas previas.

## How to test
Ejecutar `streamlit run app.py` y probar con el tema: *"Impacto del teletrabajo en la salud mental y riesgo de despido indirecto"*. El resultado debe mostrar fuentes variadas (Wikipedia, Académico) y consultas con operadores.
