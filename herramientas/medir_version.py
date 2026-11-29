"""Mide una versión en 5 pasadas y conserva cada salida para reanudar."""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from requests import Session
from pathlib import Path

raiz = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("motor", type=Path)
parser.add_argument("--contrato", type=Path)
parser.add_argument("--directorio-medicion", type=Path, default=raiz / "bitacora",
                    help="Carpeta para las respuestas, trazas y el informe de esta medición")
parser.add_argument("--rep", type=int, choices=range(1, 6), default=5, help="Pasadas por caso: dos en CI y cinco en la comparación formal")
parser.add_argument("--estado", action="store_true", help="Cuenta las salidas guardadas sin llamar al proveedor")
parser.add_argument("momento", choices=("av1", "av2"))
args = parser.parse_args()
sys.path.insert(0, str(args.motor.resolve() / "src"))
directorio_medicion = args.directorio_medicion.resolve()
destino = directorio_medicion / ("corrida_" + args.momento)
destino.mkdir(parents=True, exist_ok=True)
os.environ["FINNORTE_DIR_TRAZAS"] = str(destino)
from finnorte import evaluacion, variante
from finnorte.config import config
casos_path = raiz / "evals/v2-revisor.jsonl"
casos = evaluacion.cargar_casos(casos_path)
cfg = config()
if cfg.llm_proveedor != "gemini" or cfg.emb_proveedor != "gemini":
    sys.exit("La medición requiere Gemini.")
firma = hashlib.sha256()
def incluir(etiqueta, contenido):
    firma.update(etiqueta.encode() + b"\\0")
    firma.update(hashlib.sha256(contenido).digest())

incluir("casos", casos_path.read_bytes())
incluir("proveedor", json.dumps([cfg.llm_proveedor, cfg.llm_modelo, cfg.emb_proveedor, cfg.emb_modelo]).encode())
for patron in ("src/finnorte/*.py", "prompts/*.md", "prompts/esquemas/*.json",
               "corpus/v2-revisor/*.md", "datos/v2-revisor/codigo/*.py"):
    for ruta in sorted(args.motor.glob(patron)):
        # Solo se guardan las respuestas. La regla que las califica se aplica al final.
        if ruta.parent.name == "finnorte" and ruta.name in {"__main__.py", "evaluacion.py"}:
            continue
        incluir(ruta.relative_to(args.motor).as_posix(), ruta.read_bytes())
cache = destino / firma.hexdigest()[:16]
cache.mkdir(exist_ok=True)
if args.estado:
    guardadas = sum((cache / f"{c['id']}-{r}.json").is_file() for c in casos for r in range(1, args.rep + 1))
    print(f"{args.momento}: {guardadas} de {args.rep * len(casos)} guardadas; faltan {args.rep * len(casos) - guardadas}")
    sys.exit(0)
# Control de ritmo común a las llamadas del proceso, también para los reintentos.
proxima = 0.0
enviar = Session.send
def enviar_con_pausa(self, request, **kwargs):
    global proxima
    if request.url.endswith(":generateContent"):
        espera = proxima - time.monotonic()
        if espera > 0:
            time.sleep(espera)
        proxima = time.monotonic() + float(os.environ.get("INTERVALO_GEMINI", "4.5"))
    response = enviar(self, request, **kwargs)
    if response.status_code == 429:
        try:
            detalles = response.json()["error"].get("details", [])
        except (ValueError, KeyError):
            detalles = []
        limites = [v.get("quotaId","") for d in detalles for v in d.get("violations",[])]
        if any("perday" in limite.lower() for limite in limites):
            sys.exit("Cuota diaria agotada: " + ", ".join(limites))
        espera = max([float(d["retryDelay"].rstrip("s")) for d in detalles if d.get("retryDelay","").endswith("s")] or [60])
        time.sleep(espera + 2)
    return response
Session.send = enviar_con_pausa
variante.indice()
def medir(item):
    caso, rep = item
    archivo = cache / f"{caso['id']}-{rep}.json"
    if archivo.exists():
        return
    salida = variante.sistema(caso["entrada"])
    tmp = archivo.with_suffix(".tmp")
    tmp.write_text(json.dumps(salida, ensure_ascii=False), encoding="utf-8")
    tmp.replace(archivo)
for rep in range(1, args.rep + 1):
    for c in casos:
        medir((c, rep))
lecturas = iter(json.loads((cache / f"{c['id']}-{r}.json").read_text(encoding="utf-8")) for c in casos for r in range(1,args.rep + 1))
spec = importlib.util.spec_from_file_location("finnorte.medicion_comun", raiz / "src/finnorte/evaluacion.py")
medicion_comun = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = medicion_comun
spec.loader.exec_module(medicion_comun)
resultado = medicion_comun.evaluar(lambda _: next(lecturas), casos, repeticiones=args.rep)
resultado["modelo"] = cfg.llm_modelo
resultado["huella_motor_y_casos"] = firma.hexdigest()
resultado["sha256_casos"] = hashlib.sha256(casos_path.read_bytes()).hexdigest()
nombre = f"eval_{args.momento}" if args.rep == 5 else f"eval_{args.momento}_rep{args.rep}"
resultado["repeticiones"] = args.rep
evaluacion.guardar_reporte(resultado, directorio_medicion / (nombre + ".json"))
print(resultado["metricas"])

if args.contrato:
    filas = medicion_comun.revisar_contrato(resultado["metricas"], medicion_comun.cargar_contrato(args.contrato))
    print(medicion_comun.tabla_markdown(filas))
    if resultado["errores_sistema"] or not filas or not all(f["cumple"] for f in filas):
        sys.exit("El contrato todavía tiene metas pendientes.")
