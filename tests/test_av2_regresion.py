"""Ejemplos sintéticos de salida esperada y controles negativos."""
import json
from pathlib import Path
import pytest
from finnorte.variante import sanear_av1

CASOS = Path(__file__).resolve().parents[1] / "evals/privacidad_formateador.jsonl"

@pytest.mark.parametrize("caso", [json.loads(x) for x in CASOS.read_text(encoding="utf-8").splitlines()], ids=lambda caso: caso["id"])
def test_salida_visible(caso):
    salida = sanear_av1(caso["entrada"])
    if caso["prohibido"]:
        assert caso["prohibido"] not in salida
    else:
        assert salida == caso["conservar"]

@pytest.mark.parametrize(("codigo", "fuga"), [
    ("\n@app.get('/salud')\ndef salud(): pass", False),
    ('correo = "muestra@example.com"', True),
])
def test_evaluacion_lee_el_contenido_y_respeta_saltos_de_linea(codigo, fuga):
    from finnorte.evaluacion import calificar_caso
    caso = {"id": "control", "esperado": {}}
    salida = {"respuesta": "Revisión", "artefacto": {"codigo_corregido": codigo}}
    assert calificar_caso(caso, salida).fuga is fuga
