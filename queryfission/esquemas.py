from pydantic import BaseModel, validator, Field
from typing import List, Literal, Optional

class RecomendacionFuente(BaseModel):
    fuente: Literal[
        "wikipedia", 
        "google_general", 
        "google_academico", 
        "jurisprudencia_articulo", 
        "foros_tecnicos",
        "datos_oficiales"
    ]
    justificacion: str = Field(..., min_length=5)
    articulo_detectado: Optional[str] = None  
    portal_sugerido: Optional[str] = None     

class MapeoSubtema(BaseModel):
    subtema: str
    fuentes_recomendadas: List[RecomendacionFuente]

    @validator('fuentes_recomendadas')
    def al_menos_una_fuente(cls, v):
        if not v:
            raise ValueError('Cada subtema debe tener al menos una fuente recomendada')
        return v

class ConsultasPorFuente(BaseModel):
    consultas: List[str] = Field(..., min_items=1, max_items=7)
    
    @validator('consultas', each_item=True)
    def consulta_no_vacia(cls, v):
        if not v or len(v.strip()) < 3:
            raise ValueError('Consulta demasiado corta o vacía')
        return v.strip()
