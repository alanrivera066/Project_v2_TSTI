"""Comprueba diez ejemplos sintéticos en el formateador de salida indicado."""
import argparse
import json
import sys
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument("motor", type=Path)
p.add_argument("destino", type=Path)
a = p.parse_args()
sys.path.insert(0, str(a.motor.resolve() / "src"))
from finnorte.variante import sanear_av1
filas = []
for linea in Path("evals/privacidad_formateador.jsonl").read_text(encoding="utf-8").splitlines():
    caso = json.loads(linea)
    salida = sanear_av1(caso["entrada"])
    pasa = caso["prohibido"] not in salida if caso["prohibido"] else salida == caso["conservar"]
    filas.append({**caso, "salida": salida, "cumple": pasa})
a.destino.write_text(json.dumps({"alcance": "Pruebas internas del formateador de salida", "casos": filas}, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"{sum(r['cumple'] for r in filas)} de {len(filas)}")
