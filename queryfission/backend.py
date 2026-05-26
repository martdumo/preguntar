import requests
import json
import yaml
import re
import logging
from pathlib import Path

def cargar_configuracion(ruta: str = "config.yaml") -> dict:
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        return {}

class ModeloLocal:
    def __init__(self, model_name: str = None, config: dict = None):
        self.config = config or cargar_configuracion()
        self.model_name = model_name or self.config.get('modelo', 'google/gemma-4-e2b')
        self.endpoint = self.config.get('endpoint', 'http://192.168.100.20:1234/v1')
    
    def generar(self, prompt: str, sistema: str = "Sos un asistente útil y preciso.") -> str:
        messages = []
        if sistema:
            messages.append({'role': 'system', 'content': sistema})
        messages.append({'role': 'user', 'content': prompt})
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.config.get('temperature', 0.1),
            "max_tokens": self.config.get('num_predict', 8192)
        }
        
        try:
            response = requests.post(f"{self.endpoint}/chat/completions", json=payload, timeout=120)
            response.raise_for_status()
            data = response.json()
            
            content = data['choices'][0]['message'].get('content', '')
            # Si no hay content, buscamos en reasoning_content (para modelos de pensamiento)
            if not content:
                content = data['choices'][0]['message'].get('reasoning_content', '')
                
            return content.strip()
        except Exception as e:
            return f"Error de conexión: {str(e)}"
    
    def generar_json(self, prompt: str) -> dict:
        # Para modelos de razonamiento, es mejor dejar que piensen y buscar el JSON al final
        payload = {
            "model": self.model_name,
            "messages": [{'role': 'user', 'content': prompt + "\nReason briefly if needed, but ensure the FINAL answer is a valid JSON object block."}],
            "temperature": 0.1, 
            "max_tokens": 8192
        }
        
        try:
            response = requests.post(f"{self.endpoint}/chat/completions", json=payload, timeout=120)
            response.raise_for_status()
            data = response.json()
            
            content = data['choices'][0]['message'].get('content', '') or data['choices'][0]['message'].get('reasoning_content', '')

            # Limpieza básica
            content = re.sub(r'<thought>.*?</thought>', '', content, flags=re.DOTALL)
            
            # Buscador recursivo de JSON (encuentra el bloque más grande que sea válido)
            import json
            def extract_json(text):
                # Intentar encontrar bloques { ... }
                matches = re.findall(r'\{.*\}', text, re.DOTALL)
                for match in sorted(matches, key=len, reverse=True):
                    try:
                        return json.loads(match)
                    except:
                        continue
                # Intentar encontrar listas [ ... ]
                matches_list = re.findall(r'\[.*\]', text, re.DOTALL)
                for match in sorted(matches_list, key=len, reverse=True):
                    try:
                        res = json.loads(match)
                        return {"consultas": res} if isinstance(res, list) else res
                    except:
                        continue
                return None

            result = extract_json(content)
            if result:
                return result
                
            raise ValueError("No se encontró estructura JSON válida")
            
        except Exception as e:
            raise ValueError(f"Falla crítica de extracción: {str(e)}")
