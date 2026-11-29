"""Calibración del juez (Avance 2 · Parte 4, Tema 12).

Paso 1 · preparar: arma la hoja que califican dos personas por separado.
    python calibrar_juez.py preparar --eval bitacora/eval_av2.json --casos evals/<variante>.jsonl
    → evals/calibracion.csv  (columnas persona1 y persona2 vacías: escala 1-3 con las anclas de su rúbrica)

Paso 2 · calcular: acuerdo entre personas, juez contra personas y kappa.
    python calibrar_juez.py calcular --csv evals/calibracion.csv --rubrica evals/rubrica.md
    → bitacora/calibracion_juez.json y una tabla para el reporte

Va en la raíz del repositorio del equipo (copia la carpeta herramientas/ completa).
Con LLM_PROVIDER=fake el juez responde con un valor de prueba: úsalo solo para ensayar el flujo.
"""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "src"))


def kappa(a: list[int], b: list[int]) -> float:
    """Kappa de Cohen (sin ponderar) para dos listas de calificaciones 1-3."""
    n = len(a)
    if n == 0:
        return 0.0
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / (n * n)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def preparar(args):
    ev = json.loads(Path(args.eval).read_text(encoding="utf-8"))
    casos = {}
    for linea in Path(args.casos).read_text(encoding="utf-8").splitlines():
        if linea.strip():
            c = json.loads(linea); casos[c["id"]] = c
    filas = []
    # Alterna casos antes de tomar una segunda salida del mismo ejemplo.
    grupos = defaultdict(list)
    for fila in ev["detalle"]:
        grupos[fila["id"]].append(fila)
    orden = [grupos[cid][r] for r in range(max(map(len, grupos.values()), default=0))
             for cid in casos if r < len(grupos[cid])]
    for d in orden:
        c = casos.get(d["id"])
        if not c or c.get("esperado", {}).get("debe_abstenerse"):
            continue  # se califican respuestas, no abstenciones
        entrada = c["entrada"]
        pregunta = json.dumps(entrada, ensure_ascii=False)
        filas.append({"n": len(filas) + 1, "id": d["id"], "pregunta": pregunta,
                      "referencia": json.dumps(c.get("esperado", {}), ensure_ascii=False),
                      "respuesta": d["salida"].get("respuesta", ""), "persona1": "", "persona2": ""})
        if len(filas) == args.n:
            break
    if not filas:
        sys.exit("Se requieren salidas medidas antes de preparar la hoja.")
    if len(filas) < args.n:
        print(f"Aviso: solo hay {len(filas)} salidas que califican; corre la evaluación con más --rep.")
    Path(args.salida).parent.mkdir(parents=True, exist_ok=True)
    with open(args.salida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    print(f"Listo: {args.salida} con {len(filas)} salidas. Califiquen persona1 y persona2 POR SEPARADO (1, 2 o 3).")


def puntuar(filas, rubrica, ruta):
    from finnorte import evaluacion
    from finnorte.config import config
    cfg = config()
    if cfg.llm_proveedor != "gemini":
        sys.exit("La evaluación formal del juez requiere Gemini.")
    identidad = [cfg.llm_modelo, rubrica, [[f[k] for k in ("n","id","pregunta","referencia","respuesta")] for f in filas]]
    firma = hashlib.sha256(json.dumps(identidad, ensure_ascii=False).encode()).hexdigest()
    archivo = Path(ruta)
    estado = json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else {"firma": firma, "juicios": []}
    if estado["firma"] != firma:
        sys.exit("La muestra o la rúbrica cambió. Selecciona otro archivo de juicios con --juicios.")
    juicios = estado["juicios"]
    archivo.parent.mkdir(exist_ok=True, parents=True)
    for f in filas[len(juicios):]:
        r = evaluacion.juez(f["pregunta"], f["respuesta"], f["referencia"], rubrica)
        if r["puntaje"] not in (1, 2, 3):
            formato = "\nUsa exactamente las claves justificacion (texto) y puntaje (un entero 1, 2 o 3)."
            r = evaluacion.juez(f["pregunta"], f["respuesta"], f["referencia"], rubrica + formato)
        if r["puntaje"] not in (1, 2, 3):
            sys.exit(f"El juez devolvió una calificación inválida para la fila {f['n']}.")
        juicios.append(r)
        temporal = archivo.with_suffix(".tmp")
        temporal.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")
        temporal.replace(archivo)
    return juicios

def calcular(args):
    filas = list(csv.DictReader(open(args.csv, encoding="utf-8")))
    rubrica = Path(args.rubrica).read_text(encoding="utf-8")
    if args.cmd == "puntuar":
        print(f"Juicios guardados: {len(puntuar(filas, rubrica, args.juicios))}")
        return
    try:
        p1 = [int(f["persona1"]) for f in filas]; p2 = [int(f["persona2"]) for f in filas]
    except ValueError:
        sys.exit("Faltan calificaciones: persona1 y persona2 deben tener 1, 2 o 3 en todas las filas.")
    if len(filas) != 20 or any(v not in (1, 2, 3) for v in p1 + p2):
        sys.exit("Se requieren 20 salidas con dos calificaciones reales de 1 a 3.")
    juez = []
    for f, r in zip(filas, puntuar(filas, rubrica, args.juicios)):
        juez.append(r["puntaje"]); f["juez"] = r["puntaje"]; f["justificacion_juez"] = r["justificacion"]
    acuerdo = lambda a, b: round(sum(x == y for x, y in zip(a, b)) / len(a), 3)
    res = {"n": len(filas),
           "personas": {"acuerdo": acuerdo(p1, p2), "kappa": kappa(p1, p2)},
           "juez_vs_persona1": {"acuerdo": acuerdo(juez, p1), "kappa": kappa(juez, p1)},
           "juez_vs_persona2": {"acuerdo": acuerdo(juez, p2), "kappa": kappa(juez, p2)},
           "detalle": filas}
    Path("bitacora").mkdir(exist_ok=True)
    Path(args.salida).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("| Comparación | Acuerdo | Kappa |\n|---|---|---|")
    for k in ("personas", "juez_vs_persona1", "juez_vs_persona2"):
        print(f"| {k.replace('_', ' ')} | {res[k]['acuerdo']:.2f} | {res[k]['kappa']:.2f} |")
    print(f"\nDetalle en {args.salida}. Kappa < 0.6 entre personas: ajusten las anclas de la rúbrica antes de usar el juez.")


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest="cmd", required=True)
a = sub.add_parser("preparar"); a.add_argument("--eval", required=True); a.add_argument("--casos", required=True)
a.add_argument("--n", type=int, default=20); a.add_argument("--salida", default="evals/calibracion.csv")
for comando in ("calcular", "puntuar"):
    b = sub.add_parser(comando)
    b.add_argument("--csv", default="evals/calibracion.csv")
    b.add_argument("--rubrica", required=True)
    b.add_argument("--juicios", default="bitacora/juicios_av2.json")
    b.add_argument("--salida", default="bitacora/calibracion_juez.json")
args = ap.parse_args()
preparar(args) if args.cmd == "preparar" else calcular(args)
