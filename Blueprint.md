# Architectural Blueprint: QueryFission v2

QueryFission v2 está diseñado como un pipeline modular para la transformación de consultas de investigación en estrategias de búsqueda multi-motor.

## 1. Pipeline de Procesamiento

1.  **Input:** Texto libre del usuario (tema o problema).
2.  **Kernel Compression:** (Opcional) El LLM reduce el input a términos clave técnicos.
3.  **Thematic Decomposition:** División en 5-7 subtemas de investigación.
4.  **Coverage Verification:** El LLM revisa si faltan ángulos (Legal, Práctico, Psicológico) y añade subtemas si es necesario.
5.  **Contextual Routing:** Para cada subtema, se eligen las 2 mejores fuentes basadas en una taxonomía predefinida.
6.  **Query Generation:** Generación de 3 consultas por fuente usando operadores específicos (ej: `filetype:pdf`).
7.  **Semantic Deduplication:** Uso de embeddings (MiniLM) para eliminar consultas redundantes.
8.  **Output:** Plan de investigación en Markdown enriquecido.

## 2. Componentes Técnicos

### Backend de LLM (LM Studio)
- **API:** Compatible con OpenAI Chat Completions.
- **Extractor JSON:** Implementación personalizada en `backend.py` que utiliza búsqueda recursiva y validación de bloques para manejar modelos de razonamiento (Chain-of-Thought).
- **Límite de Tokens:** Configurado en 8192 para permitir procesos de pensamiento extensos.

### Capa de Validación (Pydantic)
- Estructuras estrictas para `MapeoSubtema`, `RecomendacionFuente` y `ConsultasPorFuente`.
- Manejo de fallbacks automáticos en caso de error de validación del modelo.

### Interfaz (Streamlit)
- Arquitectura asíncrona para mostrar progreso.
- Visualización jerárquica: Subtema -> Fuente -> Consultas.

## 3. Decisiones de Diseño "God Mode"
- **Reasoning-Friendly:** En lugar de prompts restrictivos, se permite el razonamiento del modelo y se extrae el resultado final mediante lógica de ventanas deslizantes.
- **Modularidad:** El `engine.py` desacopla la lógica del backend, permitiendo cambiar de proveedor de LLM con cambios mínimos.
