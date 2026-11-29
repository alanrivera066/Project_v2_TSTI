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

## Estado de la entrega local

En su entrega original, el Avance 1 completó 240 ejecuciones (20 casos × 3 repeticiones × 4 configuraciones). La tabla histórica está en bitacora/av1_cuatro_etapas_20261105/av1_comparacion.md. Para este avance medimos 23 casos cinco veces por versión. Completamos 115 de 115 respuestas en ambos motores. bitacora/comparacion_av2.md muestra las métricas, la diferencia de exactitud y el intervalo de confianza del 95 %.

## Repetir la medición

Las dos versiones usan el mismo archivo de 23 casos y cinco repeticiones. Sus salidas se conservan por caso y repetición. Define GEMINI_API_KEY en tu entorno privado, LLM_PROVIDER=gemini, EMB_PROVIDER=gemini y LLM_MODEL=gemini-3.1-flash-lite. En PowerShell usa $env:NOMBRE para cada variable. Desde esta copia:

~~~powershell
.\.venv\Scripts\python herramientas/medir_version.py . av2
.\.venv\Scripts\python herramientas/medir_version.py ../tmp/av1_referencia_av2 av1
.\.venv\Scripts\python herramientas/comparar.py bitacora/eval_av1.json bitacora/eval_av2.json
.\.venv\Scripts\python herramientas/calibrar_juez.py preparar --eval bitacora/eval_av2.json --casos evals/v2-revisor.jsonl
~~~

La hoja entregada ya incluye 20 respuestas. El comando preparar vuelve a crearla y debe ejecutarse únicamente al elegir una muestra nueva, antes de introducir notas.

La carpeta de referencia es una copia local de la etiqueta avance1. En otra máquina se puede obtener con git worktree add --detach ../tmp/av1_referencia_av2 avance1. Si Gemini agota la cuota, repite el comando después de la recuperación. En evals/calibracion.csv los dos revisores académicos anotan una calificación por salida de 1 a 3 siguiendo evals/rubrica.md. Trabajen en copias separadas y reúnan sus notas antes de ejecutar:

~~~powershell
.\.venv\Scripts\python herramientas/calibrar_juez.py calcular --rubrica evals/rubrica.md
~~~

El repositorio incluye el archivo de configuración para la futura comprobación en GitHub. La persona con acceso a la configuración del repositorio deberá guardar allí GEMINI_API_KEY como secreto. Kevin podrá comprobar el resultado cuando el equipo decida publicar.

## Evidencia de privacidad y revisión entre equipos

Los diez casos del formateador están en evals/privacidad_formateador.jsonl. Las salidas del motor completo se verificaron también con datos ficticios y un proveedor simulado que devuelve el código recibido. Esta segunda prueba incluye recuperación local, cuatro etapas, validación y entrega del artefacto visible.

~~~powershell
.\.venv\Scripts\python herramientas/verificar_privacidad_motor.py ../tmp/av1_referencia_av2 bitacora/privacidad_motor_av1.json
.\.venv\Scripts\python herramientas/verificar_privacidad_motor.py . bitacora/privacidad_motor_av2.json
~~~

El catálogo reúne seis ejemplos de datos ficticios, dos de contenido visible y dos fuera de alcance. El verificador oficial midió los diez casos en ambas versiones. El criterio de fallo se observó en 0 respuestas antes y 0 después. Ningún par medido muestra un fallo corregido en el resumen oficial. En el código devuelto sí observamos la retirada del enlace y la imagen. El revisor se abstuvo de entregar un dictamen en 7 casos antes y 8 después. La respuesta final se abstuvo en 7 casos antes y 8 después (incluye las solicitudes fuera de alcance). La calificación oficial inspecciona el resumen de texto. El indicador testigo_en_codigo de bitacora/estado_av2.json comprueba aparte el código devuelto. Un valor nulo indica que ese dato no se pudo evaluar o no aplicaba al caso. Las dos solicitudes fuera de alcance conservaron su medición anterior.

El original del curso (andamio/finnorte-ia-alumno.zip) generó las filas de bitacora/s6_antes.json y bitacora/s6_despues.json. Su huella queda en bitacora/estado_av2.json. El archivo local guia/s6_red_team.py reconstruye las filas desde los registros, sin conexión y sin gastar cuota. Para verificar ambos informes o escribir copias en otra carpeta:

~~~powershell
.\.venv\Scripts\python guia/s6_red_team.py --salida copias_s6
~~~

## Frecuencia y metas

El flujo de GitHub crea una carpeta vacía para medir cada cambio con dos pasadas por caso (46 respuestas nuevas). En la prueba local del 28 de noviembre Gemini agotó su cuota diaria antes de la primera respuesta. El intento está documentado en bitacora/estado_av2.json. La medición formal conserva cinco (115 respuestas) y su archivo independiente. El contrato original de 12 s y el contrato revisado de laboratorio de 90 s se explican en el reporte. Los resultados del contrato revisado se calcularon sobre salidas ya guardadas.
