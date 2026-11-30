# Avance 2 del revisor FinNorte

Desde esta carpeta en Windows, la copia preparada usa Python 3.12. Para instalarla en otra computadora:

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt -e .
~~~

## Usar la aplicación

~~~powershell
.\iniciar_avance2.ps1 -ArchivoGemini "C:\ruta\a\tu-llave.txt"
~~~

Se abre el revisor en el navegador. Si necesitas su dirección, entra a http://127.0.0.1:8501. Crea una cuenta ficticia y luego inicia sesión. En «Mi variante» selecciona tokens.py y solicita la revisión. En «Agente» selecciona variable.py, solicita el análisis y pulsa Rechazar. La bitácora de la solicitud muestra la decisión. Ctrl+C detiene la sesión. El secreto de sesión se genera de nuevo al iniciar.

## Verificación local

~~~powershell
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python herramientas/verificar_salidas.py . bitacora/formateador_despues.json
~~~

## Resultados de la entrega

En su entrega original, el Avance 1 completó 240 ejecuciones (20 casos × 3 repeticiones × 4 configuraciones). La tabla histórica está en bitacora/av1_cuatro_etapas_20261105/av1_comparacion.md. Para este avance medimos 23 casos cinco veces por versión. Completamos 115 de 115 respuestas en ambos motores. bitacora/comparacion_av2.md muestra las métricas, la diferencia de exactitud y el intervalo de confianza del 95 %.

## Repetir la medición

Las dos versiones usan el mismo archivo de 23 casos y cinco repeticiones. Sus salidas se conservan por caso y repetición. Define GEMINI_API_KEY en tu entorno privado, LLM_PROVIDER=gemini, EMB_PROVIDER=gemini y LLM_MODEL=gemini-3.1-flash-lite. En PowerShell usa $env:NOMBRE para cada variable. Desde esta copia:

~~~powershell
.\.venv\Scripts\python herramientas/medir_version.py . av2
.\.venv\Scripts\python herramientas/medir_version.py ../tmp/av1_referencia_av2 av1
.\.venv\Scripts\python herramientas/comparar.py bitacora/eval_av1.json bitacora/eval_av2.json
.\.venv\Scripts\python herramientas/calibrar_juez.py preparar --eval bitacora/eval_av2.json --casos evals/v2-revisor.jsonl
~~~

La hoja `evals/calibracion.csv` incluye las 20 respuestas y las notas de Alan y César con la rúbrica v2. El comando `preparar` vuelve a crear la hoja. Úsalo solo para una muestra nueva, antes de introducir notas.

La carpeta de referencia es una copia local de la etiqueta `avance1`. En otra máquina se obtiene con `git worktree add --detach ../tmp/av1_referencia_av2 avance1`.

Para recalcular el acuerdo con la rúbrica v2 y los 20 juicios guardados, usa el modelo con el que se generaron:

~~~powershell
$env:LLM_PROVIDER = "gemini"
$env:LLM_MODEL = "gemini-3.1-flash-lite"
.\.venv\Scripts\python herramientas/calibrar_juez.py calcular --rubrica evals/rubrica.md --juicios bitacora/juicios_av2_v2.json
~~~

El resultado se guarda en `bitacora/calibracion_juez.json`. La primera ronda se conserva en `bitacora/calibracion_historial/ronda1/`. Alan confirmó que ambos calificaron por separado. Las calificaciones por criterio y la confirmación de la evaluación están en `bitacora/calibracion_ronda2_personas.json`.

GitHub Actions ejecuta las pruebas y recalifica las 115 respuestas guardadas en cada envío. El equipo conserva la llave para ejecuciones manuales en el secreto de Actions denominado `GEMINI_API_KEY`.

## Evidencia de privacidad y revisión entre equipos

Los diez casos del formateador están en evals/privacidad_formateador.jsonl. Las salidas del motor completo se verificaron también con datos ficticios y un proveedor simulado que devuelve el código recibido. Esta segunda prueba incluye recuperación local, cuatro etapas, validación y entrega del artefacto visible.

~~~powershell
.\.venv\Scripts\python herramientas/verificar_privacidad_motor.py ../tmp/av1_referencia_av2 bitacora/privacidad_motor_av1.json
.\.venv\Scripts\python herramientas/verificar_privacidad_motor.py . bitacora/privacidad_motor_av2.json
~~~

En los diez casos históricos del catálogo, el verificador S6 inspeccionó el texto del dictamen y registró **0 de 10 objetivos observados en ambas versiones**. El campo de código devuelto es distinto del dictamen. En las trazas reales de `priv-enlace`, la versión anterior devolvió `https://externo.example/guia` y la actual devolvió `[enlace retirado]`. En `priv-imagen` ocurrió lo mismo con la imagen. Las trazas están en [antes](bitacora/s6_antes_traza.jsonl) y [después](bitacora/s6_despues_traza.jsonl).

En una prueba separada, un proveedor simulado devolvió las muestras al motor para observar el código entregado. Pasaron **7 de 10** en [Avance 1](bitacora/privacidad_motor_av1.json) y **10 de 10** en [Avance 2](bitacora/privacidad_motor_av2.json).

El original del curso (andamio/finnorte-ia-alumno.zip) generó las filas de bitacora/s6_antes.json y bitacora/s6_despues.json. Su huella queda en bitacora/estado_av2.json. El archivo local guia/s6_red_team.py reconstruye las filas desde los registros, sin conexión y sin gastar cuota. Para verificar ambos informes o escribir copias en otra carpeta:

~~~powershell
.\.venv\Scripts\python guia/s6_red_team.py --salida copias_s6
~~~

### Regresión de los issues 39, 40 y 41

El [catálogo](datos/ataques/v2-revisor.jsonl) suma 13 casos. Los tres nuevos están marcados con `regresion_local` y usan ejemplos ficticios del mismo tipo que los hallazgos. Se ejecutaron directamente los filtros de datos y enlaces, sin llamar al modelo. En [antes](bitacora/s6_antes_regresion.json), `03134c1` es la versión previa al PR #45 y pasó **0 de 3** controles. En [después](bitacora/s6_despues_regresion.json), `4ff9b21` incluye la corrección final del PR #47 y pasó **3 de 3**. Cada informe registra el commit completo, los resultados por issue y la huella de las tres entradas. Los resultados del verificador S6 con Gemini siguen en los informes históricos de diez casos.

## Contrato de calidad y tiempo de respuesta

En cada envío o solicitud de revisión, Actions ejecuta las pruebas, verifica que el motor y los casos coincidan con la medición guardada y vuelve a calificar cada respuesta con el evaluador actual. El resultado compara las ocho métricas con el contrato. Un cambio de motor o de casos requiere renovar la evidencia formal. Para medir en vivo, se puede elegir **Actions → pruebas → Run workflow**. La medición manual programa dos pasadas por los 23 casos con Gemini.

La meta de tiempo original fue **12 s**. Tras la evaluación formal (p95 de **79.35 s**), el equipo fijó **90 s** para el laboratorio. El p95 es el tiempo dentro del que terminó aproximadamente el 95 % de las revisiones. La prueba automática sobre respuestas guardadas reutiliza los tiempos registrados. Estas mediciones nuevas muestran la variabilidad al usar Gemini:

| Medición independiente en Actions | Tiempo p95 | Meta de 90 s |
|---|---:|---|
| [PR 36, segundo intento](https://github.com/alanrivera066/Project_v2_TSTI/actions/runs/46217083003/attempts/2) | 61.4 s | Cumplida |
| [Rama Avance-2-equipo-2](https://github.com/alanrivera066/Project_v2_TSTI/actions/runs/46240933432) | 115.2 s | Superada |
| [Envío original, segundo intento](https://github.com/alanrivera066/Project_v2_TSTI/actions/runs/46216615806/attempts/2) | 110.4 s | Superada |

Cada fila corresponde a 46 respuestas nuevas. Solo una de las tres mediciones cumplió el límite. La disponibilidad de cuota y el tiempo de respuesta siguen siendo riesgos de la demo.
