from .core import (
    comprimir_a_kernel, 
    descomponer_en_subtemas, 
    verificar_cobertura_multifuente, 
    mapear_fuentes_para_subtema, 
    generar_consultas_multifuente
)
from .utils import eliminar_duplicados_por_fuente, guardar_estado_v2

class QueryFissionEngineV2:
    def __init__(self, modelo, buscador=None, config: dict = None):
        self.modelo = modelo
        self.buscador = buscador
        self.config = config or {}

    def run(self, tema_usuario: str) -> dict:
        print(f"🚀 Iniciando QueryFission v2 para: {tema_usuario[:50]}...")
        
        # 1. Compresión Kernel
        if self.config.get('usar_kernel', True):
            print("🧠 Comprimiendo a kernel...")
            kernel = comprimir_a_kernel(self.modelo, tema_usuario)
            print(f"   Kernel generado: {kernel}")
        else:
            kernel = tema_usuario

        # 2 & 3. Descomposición y Cobertura
        print("🔀 Descomponiendo en subtemas...")
        subtemas = descomponer_en_subtemas(self.modelo, kernel)
        subtemas = verificar_cobertura_multifuente(self.modelo, tema_usuario, subtemas)
        
        resultado_final = {}
        
        # 4. Procesamiento por subtema
        for subtema in subtemas:
            print(f"\n🔄 Procesando subtema: {subtema}")
            
            mapeo = mapear_fuentes_para_subtema(self.modelo, subtema)
            print(f"   📍 Fuentes asignadas: {[f.fuente for f in mapeo.fuentes_recomendadas]}")
            
            consultas = generar_consultas_multifuente(self.modelo, mapeo, self.config.get('consultas_por_fuente', 3))
            consultas = eliminar_duplicados_por_fuente(consultas, self.config.get('umbral_deduplicacion', 0.92))
            
            # Compatibilidad Pydantic v1 y v2
            mapeo_dict = mapeo.model_dump() if hasattr(mapeo, 'model_dump') else mapeo.dict()
            
            resultado_final[subtema] = {
                "mapeo_fuentes": mapeo_dict,
                "consultas_ejecutables": consultas
            }
            
            if self.config.get('guardar_estado', True):
                guardar_estado_v2({
                    "tema_original": tema_usuario,
                    "kernel": kernel,
                    "subtemas": subtemas,
                    "procesados": list(resultado_final.keys()),
                    "resultados": resultado_final
                })
        
        print("\n✅ Generación completada.")
        return resultado_final
