import argparse
import os
from .backend import ModeloLocal, cargar_configuracion
from .engine import QueryFissionEngineV2
from .utils import generar_markdown_enriquecido

def main():
    parser = argparse.ArgumentParser(description="QueryFission v2 - Orquestador de Búsquedas Inteligente")
    parser.add_argument("tema", type=str, help="Tema de investigación o problemática a analizar")
    parser.add_argument("--no-kernel", action="store_true", help="Desactiva la compresión de la pregunta")
    parser.add_argument("--config", type=str, default="config.yaml", help="Ruta al archivo de configuración")
    
    args = parser.parse_args()
    
    # Carga de configuración y backend
    config = cargar_configuracion(args.config)
    if args.no_kernel:
        config['usar_kernel'] = False
        
    modelo = ModeloLocal(config=config)
    engine = QueryFissionEngineV2(modelo=modelo, config=config)
    
    # Ejecución
    resultados = engine.run(args.tema)
    
    # Formateo y guardado
    md_content = generar_markdown_enriquecido(resultados, args.tema)
    
    # Limpiar nombre de archivo
    nombre_limpio = "".join(c if c.isalnum() else "_" for c in args.tema[:25]).strip("_")
    filename = f"plan_{nombre_limpio}.md"
    
    with open(filename, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    print(f"📄 ¡Éxito! Plan de búsqueda exportado a: {filename}")

if __name__ == "__main__":
    main()
