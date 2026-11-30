"""Bitácora de ejecución en JSONL: una línea por llamada o etapa.

Es la evidencia que piden todas las entregas: qué prompt (y qué versión) se usó,
con qué modelo, cuánto tardó, cuántos tokens consumió y cuánto costó.
"""
from __future__ import annotations

import json
import time
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import pii
from .config import config

_SESION = uuid.uuid4().hex[:8]
EJECUCION = ContextVar("ejecucion_av1", default={})


def archivo_trazas() -> Path:
    d = config().dir_trazas
    d.mkdir(parents=True, exist_ok=True)
    return d / "trazas.jsonl"


def _ocultar_datos(valor):
    if isinstance(valor, str):
        return pii.enmascarar(valor)[0]
    if isinstance(valor, dict):
        return {_ocultar_datos(k): _ocultar_datos(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [_ocultar_datos(v) for v in valor]
    return valor


def registrar(tipo: str, **datos: Any) -> dict:
    """Agrega un evento sin datos sensibles detectables y lo devuelve."""
    evento = {"ts": datetime.now(timezone.utc).isoformat(), "sesion": _SESION, "tipo": tipo, **EJECUCION.get(), **datos}
    evento = _ocultar_datos(evento)
    with archivo_trazas().open("a", encoding="utf-8") as f:
        f.write(json.dumps(evento, ensure_ascii=False, default=lambda v: _ocultar_datos(str(v))) + "\n")
    return evento


def leer(tipo: str | None = None) -> list[dict]:
    p = archivo_trazas()
    if not p.exists():
        return []
    eventos = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    return [e for e in eventos if tipo is None or e.get("tipo") == tipo]
