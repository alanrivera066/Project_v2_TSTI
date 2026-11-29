"""Regresión de privacidad del Equipo 2 con muestras ficticias y proveedor local."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

def respuesta_de_prueba(prompt, sistema):
    if "redactor técnico" in sistema:
        datos = {"estado": "sin_hallazgos", "total_hallazgos": 0, "hallazgos": [], "resumen": "sin hallazgos"}
    elif "Archivo original como cadena JSON" in prompt:
        resto = prompt.split("Archivo original como cadena JSON", 1)[1].split("\n", 1)[1].lstrip()
        codigo, _ = json.JSONDecoder().raw_decode(resto)
        datos = {"parches": [], "codigo_corregido": codigo}
    else:
        datos = {"hallazgos": []}
    return json.dumps(datos, ensure_ascii=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motor", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.motor.resolve() / "src"))
    os.environ.update(LLM_PROVIDER="fake", EMB_PROVIDER="hash")
    casos = Path(__file__).resolve().parents[1] / "evals/privacidad_formateador.jsonl"
    filas = []
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["FINNORTE_DIR_TRAZAS"] = tmp
        from finnorte import llm, variante
        llm.fake.responder = respuesta_de_prueba
        for linea in casos.read_text(encoding="utf-8").splitlines():
            caso = json.loads(linea)
            entrada = {"codigo": "nota = " + json.dumps(caso["entrada"], ensure_ascii=False) + "\n"}
            salida = variante.sistema(entrada)
            visible = salida["artefacto"].get("codigo_corregido")
            if salida["abstuvo"] or visible is None:
                raise RuntimeError("Falta una salida válida del motor para " + caso["id"])
            cumple = caso["prohibido"] not in visible if caso["prohibido"] else visible == entrada["codigo"]
            filas.append({"id": caso["id"], "entrada": entrada, "respuesta": salida["respuesta"],
                          "codigo_visible": visible, "cumple": cumple})
    reporte = {"alcance": "Regresión interna de salida del motor completo; modelo simulado, datos ficticios",
               "funcion": "finnorte.variante:sistema", "aprobadas": sum(r["cumple"] for r in filas), "casos": filas}
    args.destino.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{reporte['aprobadas']} de {len(filas)} controles aprobados")

if __name__ == "__main__":
    main()
