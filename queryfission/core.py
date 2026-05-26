import re
import time
import json
from .esquemas import MapeoSubtema, RecomendacionFuente

# Diccionario Maestro de Reglas por Fuente
REGLAS_POR_FUENTE = {
    "wikipedia": {
        "instruccion": "Generá consultas para Wikipedia. Usá títulos exactos. Incluí 'site:es.wikipedia.org'.",
        "max_palabras": 6,
        "ejemplos": ["site:es.wikipedia.org 'Despido indirecto'", "site:es.wikipedia.org 'Burnout laboral'"]
    },
    "google_academico": {
        "instruccion": "Generá consultas para Google Académico (Scholar). Usá 'filetype:pdf', 'intitle:' o 'author:'.",
        "max_palabras": 10,
        "ejemplos": ["teletrabajo salud mental filetype:pdf", "intitle:'despido indirecto' impacto psicologico"]
    },
    "jurisprudencia_articulo": {
        "instruccion": "Generá consultas de Jurisprudencia legal. Usá números de leyes y artículos entre comillas.",
        "max_palabras": 15,
        "ejemplos": ['"Artículo 242" Ley de Contrato de Trabajo jurisprudencia', '"Ley 27.555" teletrabajo fallos']
    },
    "foros_tecnicos": {
        "instruccion": "Generá consultas para foros y comunidades. Usá site:reddit.com, site:stackoverflow.com o 'solución'.",
        "max_palabras": 8,
        "ejemplos": ["site:reddit.com burnout teletrabajo experiencias", "site:quora.com legalidad despido remoto"]
    },
    "datos_oficiales": {
        "instruccion": "Generá consultas para organismos oficiales y estadísticas. Usá site:*.gob.* o site:*.org.",
        "max_palabras": 10,
        "ejemplos": ["site:ilo.org teletrabajo mental health report 2024", "site:argentina.gob.ar estadisticas empleo remoto"]
    },
    "google_general": {
        "instruccion": "Generá consultas generales optimizadas. Usá operadores como 'AND', 'OR' y comillas.",
        "max_palabras": 12,
        "ejemplos": ["impacto 'salud mental' teletrabajo -anuncio", "consecuencias 'despido indirecto' 2024"]
    }
}

# 1. Compresión Kernel (Optimizado)
def comprimir_a_kernel(modelo, texto: str) -> str:
    prompt = (
        "Reducí el siguiente tema a su esencia técnica pura (Kernel). "
        "Eliminá verbos innecesarios, artículos y saludos. "
        "Mantené términos legales, nombres propios y conceptos clave.\n\n"
        f"TEMA: {texto}\n\n"
        "Kernel (máx 12 palabras):"
    )
    respuesta = modelo.generar(prompt, sistema="Actuá como un compresor de datos lingüísticos.").strip()
    # Limpieza de comillas si el modelo las pone
    respuesta = respuesta.replace('"', '').replace('Kernel:', '').strip()
    return respuesta if len(respuesta.split()) < 20 else " ".join(respuesta.split()[:12])

# 2. Descomposición de Subtemas
def descomponer_en_subtemas(modelo, tema: str) -> list[str]:
    prompt = (
        "Como investigador senior, dividí este tema en 5 subtemas clave para una investigación exhaustiva. "
        "Cada subtema debe ser una pregunta o frase corta. "
        "Respondé exclusivamente con una lista numerada.\n\n"
        f"TEMA: {tema}"
    )
    respuesta = modelo.generar(prompt, sistema="Sos un experto en metodología de la investigación.")
    lineas = re.findall(r'^\s*\d+\.\s*(.*)', respuesta, re.MULTILINE)
    return [linea.strip() for linea in lineas if len(linea.strip()) > 10][:7]

def verificar_cobertura_multifuente(modelo, tema_original: str, subtemas: list[str]) -> list[str]:
    subtemas_str = "\n".join(f"- {s}" for s in subtemas)
    prompt = (
        "Revisá si esta lista de subtemas cubre los ángulos legal, práctico y psicológico del tema principal. "
        "Si falta algo CRÍTICO, respondé con 'FALTA: [pregunta de investigación detallada]'. "
        "Si está bien, respondé 'COMPLETO'.\n\n"
        f"TEMA ORIGINAL: {tema_original}\n"
        f"SUBTEMAS ACTUALES:\n{subtemas_str}"
    )
    respuesta = modelo.generar(prompt).strip()
    if "FALTA:" in respuesta:
        nuevo = respuesta.split("FALTA:")[-1].strip().replace("[", "").replace("]", "")
        if len(nuevo) > 15 and nuevo not in subtemas:
            subtemas.append(nuevo)
    return subtemas

# 3. Enrutamiento (Optimizado para Reasoning)
def mapear_fuentes_para_subtema(modelo, subtema: str) -> MapeoSubtema:
    prompt = (
        f"Analizá el subtema: '{subtema}'\n\n"
        "Elegí las 2 fuentes más profesionales entre: wikipedia, google_general, google_academico, jurisprudencia_articulo, foros_tecnicos, datos_oficiales.\n\n"
        "Formato JSON requerido:\n"
        "{\n"
        "  \"subtema\": \"" + subtema + "\",\n"
        "  \"fuentes_recomendadas\": [\n"
        "    {\"fuente\": \"nombre\", \"justificacion\": \"explicación de utilidad\"}\n"
        "  ]\n"
        "}"
    )
    
    try:
        raw = modelo.generar_json(prompt)
        # Sanitización de nombres de fuentes por si el modelo inventa
        validas = list(REGLAS_POR_FUENTE.keys())
        # Corregir claves comunes que cambian los modelos
        if 'recommendations' in raw: raw['fuentes_recomendadas'] = raw['recommendations']
        if 'fuentes' in raw: raw['fuentes_recomendadas'] = raw['fuentes']
        
        for f in raw.get('fuentes_recomendadas', []):
            if f['fuente'] not in validas: f['fuente'] = "google_general"
        return MapeoSubtema(**raw)
    except:
        return MapeoSubtema(
            subtema=subtema,
            fuentes_recomendadas=[RecomendacionFuente(fuente="google_general", justificacion="Seleccionado por redundancia de seguridad.")]
        )

# 4. Generación de Consultas (Consultas Reales, no recortes)
def generar_consultas_multifuente(modelo, mapeo: MapeoSubtema, consultas_por_fuente: int = 3) -> dict[str, list[str]]:
    resultados = {}
    for fuente_info in mapeo.fuentes_recomendadas:
        tipo_fuente = fuente_info.fuente
        reglas = REGLAS_POR_FUENTE[tipo_fuente]
        
        prompt = (
            f"Como experto en {tipo_fuente}, generá {consultas_por_fuente} consultas de búsqueda para: '{mapeo.subtema}'.\n"
            f"REGLA TÉCNICA: {reglas['instruccion']}\n"
            f"EJEMPLO: {reglas['ejemplos'][0]}\n\n"
            "USÁ operadores avanzados. NO repitas el título. USÁ sinónimos técnicos.\n"
            "Respondé con el JSON: {\"consultas\": [\"c1\", \"c2\", \"c3\"]}"
        )
        
        try:
            raw = modelo.generar_json(prompt)
            if isinstance(raw, list): raw = {"consultas": raw}
            consultas = raw.get("consultas", [])
            # Validar que no sean solo recortes
            validas = [c.strip() for c in consultas if isinstance(c, str) and len(c.strip()) > 8][:consultas_por_fuente]
            if validas: 
                resultados[tipo_fuente] = validas
            else:
                raise ValueError("Consultas vacías o muy cortas")
        except:
            # Fallback semántico mejorado
            palabras = [p for p in mapeo.subtema.split() if len(p) > 4]
            q_fallback = f"{tipo_fuente.replace('_', ' ')} {' '.join(palabras[:5])}"
            resultados[tipo_fuente] = [q_fallback.strip()]
            
    return resultados
