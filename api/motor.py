"""El servicio usa el motor de la misma copia del equipo."""
from pathlib import Path
from finnorte import llm, variante
RAIZ = Path(__file__).resolve().parents[1]

class MotorNoDisponible(RuntimeError):
    pass

def cargar_motor():
    return variante, llm

def revisar(codigo):
    try:
        return variante.sistema({"codigo": codigo})
    except llm.LLMError as exc:
        raise MotorNoDisponible("Proveedor de revisión no disponible") from exc
