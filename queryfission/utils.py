import json
import os
from datetime import datetime
from sentence_transformers import SentenceTransformer, util

# 1. Deduplicación por Similitud Coseno
def eliminar_duplicados_por_fuente(consultas_por_fuente: dict[str, list[str]], umbral: float = 0.92) -> dict[str, list[str]]:
    # Cargamos el modelo en CPU para no consumir VRAM
    modelo_emb = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
    resultados = {}
    
    for tipo_fuente, consultas in consultas_por_fuente.items():
        if len(consultas) <= 1:
            resultados[tipo_fuente] = consultas
            continue
            
        embeddings = modelo_emb.encode(consultas, convert_to_tensor=True, show_progress_bar=False)
        indices_a_borrar = set()
        
        for i in range(len(consultas)):
            if i in indices_a_borrar:
                continue
            for j in range(i+1, len(consultas)):
                if j in indices_a_borrar:
                    continue
                sim = util.cos_sim(embeddings[i], embeddings[j]).item()
                if sim >= umbral:
                    # Descartamos la más larga o la que apareció después
                    if len(consultas[j]) >= len(consultas[i]):
                        indices_a_borrar.add(j)
                    else:
                        indices_a_borrar.add(i)
        
        resultados[tipo_fuente] = [q for idx, q in enumerate(consultas) if idx not in indices_a_borrar]
    
    return resultados

# 2. Persistencia de Estado
ESTADO_ARCHIVO = "estado_queryfission_v2.json"

def guardar_estado_v2(estado: dict):
    estado['timestamp'] = datetime.now().isoformat()
    estado['version'] = '2.0'
    with open(ESTADO_ARCHIVO, 'w', encoding='utf-8') as f:
        json.dump(estado, f, indent=2, ensure_ascii=False)

def cargar_estado_v2() -> dict:
    if os.path.exists(ESTADO_ARCHIVO):
        with open(ESTADO_ARCHIVO, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "tema_original": "",
        "kernel": "",
        "subtemas": [],
        "procesados": [],
        "resultados": {}
    }

# 3. Exportación a Markdown
def generar_markdown_enriquecido(resultados: dict, tema: str) -> str:
    fecha = datetime.now().strftime("%d/%m/%Y")
    md = [f"# Plan de Investigación: \"{tema}\"\n\n*Generado por QueryFission v2 | {fecha}*\n\n---"]
    
    total_consultas = 0
    total_subtemas = len(resultados)
    
    for subtema, datos in resultados.items():
        md.append(f"\n## Subtema: {subtema}")
        mapeo = datos.get("mapeo_fuentes", {})
        
        for fuente, consultas in datos.get("consultas_ejecutables", {}).items():
            if not consultas:
                continue
                
            md.append(f"\n### 🔍 {fuente.replace('_', ' ').title()}")
            md.append("| Consulta | Longitud |")
            md.append("|----------|----------|")
            for q in consultas:
                md.append(f"| `{q}` | {len(q.split())} palabras |")
                total_consultas += 1
                
        md.append("\n---")
        
    md.append("\n## 📊 Estadísticas del Plan")
    md.append(f"- **Total de subtemas:** {total_subtemas}")
    md.append(f"- **Consultas generadas (únicas):** {total_consultas}")
    
    return "\n".join(md)
