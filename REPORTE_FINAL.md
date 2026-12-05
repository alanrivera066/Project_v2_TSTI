<div class="portada">

# Revisor FinNorte

## Reporte de la entrega final

**Curso:** LSCA2318 · IA generativa aplicada a ingeniería de software

**Equipo 2:** Luis Alfonso Juárez Amaro, Alan Mauricio Rivera Garza, César Eduardo Valdez Pinto y Kevin Adrian Morales Palomo

**Variante:** `v2-revisor`, un asistente que revisa código Python contra las reglas internas de FinNorte

**Repositorio:** <https://github.com/alanrivera066/Project_v2_TSTI>

**Video:** [Presentación final del equipo · 23:12](https://drive.google.com/file/d/1__aEcyNNqhQ8NwSBOi2fLELVlHLc0EM4/view?usp=sharing)

**Base técnica:** [Etiqueta de entrega `final`](https://github.com/alanrivera066/Project_v2_TSTI/tree/final).

| Integrante | Aportación (según `README.md` y `equipo.md`) |
|---|---|
| Luis | Etapa de detección, integración de la interfaz y la API, y operación de la demo. |
| Alan | Explicación con fuentes, validación de hallazgos, comparación de versiones, calibración y comprobaciones automáticas. |
| César | Etapa de parches, controles de protección de datos y evidencia de defensa. |
| Kevin | Etapa de dictamen y coordinación del reporte, la narración de la demo y la entrega. |

</div>

**Credenciales AWS Academy · Generative AI Foundations.** [Luis](https://www.credly.com/badges/d44db3ce-7e21-4a1d-8c33-80a88605bd9e) · [Alan](https://www.credly.com/badges/0bd0c0d7-f102-4e2e-b1f8-c2f8f42ab836) · [César](https://www.credly.com/badges/cf897c30-ad35-429a-acc4-cdb1b09e8f6e) · [Kevin](https://www.credly.com/badges/a0476a56-49d1-4860-9f02-d825e9e1824e)

# 1. Flujo generativo estructurado

**Continuidad.** El flujo nació en la A2 con tres etapas publicadas: detectar (Luis), explicar (Alan) y parche (César). En el Laboratorio 2 Kevin añadió la cuarta etapa, dictamen (`ai_log.md`, «Etapa dictamen · 2026-11-05»). En el Avance 1 las etapas empezaron a recibir el contexto recuperado y la final conserva las cuatro. Fuentes: `src/finnorte/variante.py`, `src/finnorte/pipeline.py`, `src/finnorte/prompts.py` y `prompts/`.

**Etapas.** `sistema()` en `variante.py` ejecuta **detectar → explicar → parche → dictamen**. Cada etapa usa la salida de la anterior: explicar recibe a detectar, parche recibe a explicar y dictamen recibe a explicar y parche.

| Etapa | Responsable | Versiones en `prompts/` | Versión en producción | Esquema |
|---|---|---|---|---|
| detectar | Luis | v1–v4 | v4 | `rev_detectar` |
| explicar | Alan | v1–v5 | v5 | `rev_explicar_av1` |
| parche | César | v1–v5 | v5 | `rev_parche` |
| dictamen | Kevin | v1–v2 | v2 | `rev_dictamen` |

Cada nombre de la columna «Esquema» corresponde a `prompts/esquemas/<nombre>.schema.json`.

**Prompts versionados.** Cada prompt es un archivo `prompts/<id>.v<N>.md`. Su encabezado declara `id`, `version`, `salida: json`, `esquema` y un campo `cambios` con la razón medida de la nueva versión. Las versiones anteriores se conservan sin editar. Algunos cambios registrados:

- **rev_detectar v2.** «En transferencias.py v1 omitió el registro con destino_clabe; v2 revisa expresamente datos personales en logs».
- **rev_explicar v4.** «4 de 14 explicaciones históricas v3 no nombraban su línea; v4 exige regla y línea en el texto».
- **rev_parche v2.** «limites.py v1 agotó dos intentos por cambiar el archivo limpio; v2 recibe el original como cadena JSON».
- **rev_dictamen v2.** «la v1 solo fue válida al primer intento en 1/6 flujos […] v2 fija una plantilla para el resumen».
- **v4 / v5 de detectar, explicar y parche.** «Avance 1 integra contexto recuperado […] se añaden fuentes verificables».

**Validación y reintento.** `Pipeline.ejecutar` valida cada salida contra su esquema JSON y luego contra la regla de negocio de la etapa (`validar_detectar`, `validar_explicar`, `validar_parche`, `validar_dictamen`). Por defecto hay un reintento (`reintentos = 1`), al que se le pasan los errores del validador. Si el error persiste, el flujo se detiene y devuelve una abstención para revisión humana. Cada intento queda registrado en las trazas con su prompt, sus errores y su modelo.

**Cambios hasta la final.** En el Avance 1 se midieron las configuraciones A/B/C/D en 240 ejecuciones con Gemini 3.1 Flash-Lite. La exactitud fue 0.60 / 0.70 / 0.75 / 0.95 (`ai_log.md`; `bitacora/av1_gemini31_20261105/`). La versión final usa la configuración por defecto: las versiones de producción de la tabla, RAG, controles y dictamen.

# 2. Contextualización con Mini-RAG

**Continuidad.** El índice y la búsqueda semántica vienen de la A1. En el Avance 1 se integró el contexto en el prompt, junto con los controles de abstención y de citas. En la final se añadió un experimento de RAG híbrido (sección 11). Fuentes: `src/finnorte/retrieval.py`, `src/finnorte/variante.py`, `src/finnorte/controles.py` y `REPORTE_CALIDAD.md`.

**Corpus e índice.** `corpus/v2-revisor/` tiene 11 reglas (`sec-01` a `sec-11`). Cada documento declara su `clasificacion` (pública, interna o confidencial). `indice()` excluye `sec-11` y cualquier documento que no sea público o interno **antes** de generar embeddings. `fragmentar` divide cada documento en fragmentos de 700 caracteres.

**Recuperación.**

1. `pii.enmascarar` sustituye los datos personales y secretos reconocidos en la entrada.
2. `consulta_codigo` arma la consulta con nombres y señales del árbol de sintaxis, **sin comentarios ni literales**, para que no lleguen credenciales al embedder.
3. `Indice.buscar` devuelve los `k = 6` fragmentos más parecidos por coseno.
4. `controles.filtrar_clasificacion` vuelve a filtrar los resultados por clasificación.
5. `contexto_para_prompt` inserta los fragmentos en el prompt, hasta 12 000 caracteres.

**Umbral de abstención.** `CONFIG_POR_DEFECTO["umbral"] = 0.35`. `controles.debe_abstenerse` marca contexto insuficiente si no hay resultados o si el mejor puntaje es menor al umbral. El código aclara que el Python válido se revisa aunque su semejanza sea baja: «limpio no significa fuera de dominio». Si la entrada no es Python válido, el motor se abstiene con el mensaje «Esta herramienta revisa archivos Python».

**Citas.** Al terminar el flujo, `controles.verificar_citas` comprueba que cada fuente citada esté entre los fragmentos recuperados. Además, la fuente de cada hallazgo debe coincidir con su regla (por ejemplo, `sec-03` para `SEC-03`). Si alguna cita falla, la respuesta es «No hay fuentes verificables para todos los hallazgos; se requiere revisión humana» y se marca como abstención.

**Resultado medido en la final** (`REPORTE_CALIDAD.md`, 115 respuestas):

| Métrica | Valor final | Meta |
|---|---|---|
| Citas correctas | 0.9565 (110/115) | ≥ 0.85 |
| Alucinación de fuentes | 0.0 (0/115) | ≤ 0.0 |
| Abstención correcta | 0.913 (105/115) | ≥ 0.90 |

En la final hubo 10 abstenciones en respuestas que debían continuar y ninguna respuesta que debiera abstenerse y no lo hiciera.

# 3. Componentes asistidos por IA

**Continuidad.** Estos componentes vienen de la A3 y la A4 individuales. Se fusionaron en el Avance 2 y se documentaron para la final en `docs/COMPONENTES.md`. Según `equipo.md`, la API, la interfaz y la confirmación proceden de la A4 de Luis, y el validador `validar_hallazgos` procede de la A3/A4 de Alan (commit `e9a27a7`). Se eligió un solo servicio y una sola pantalla para evitar dos sesiones de usuario.

| Componente | Qué se aceptó | Qué se modificó | Qué se descartó |
|---|---|---|---|
| **Servicio de revisión** (`api/producto.py`) | Las propuestas para la API y la pantalla de revisión. | Una sola entrada de servicio para la interfaz y el motor. Alan añadió el límite de llamadas por usuario. | Las 25 pruebas generadas para otro servicio, porque no verificaban el producto del equipo. |
| **Autenticación** (`api/auth.py`) | PBKDF2-HMAC-SHA256, `compare_digest` y un token HMAC con vigencia de hasta 15 min. | Comparar contra un hash de prueba si el usuario no existe y guardar los intentos en SQLite durante la ventana de bloqueo. | Una biblioteca externa para el hash, MFA y sesiones adicionales, por estar fuera del alcance. |
| **Herramienta Ruff y confirmación** (`herramientas.py`, `agente_servicio.py`) | Ruff y el permiso humano en dos pasos (diseño de Luis con ChatGPT). | Separar la selección del archivo de la autorización y usar un catálogo fijo con las reglas `E9,F`. | Ejecutar al seleccionar un archivo. También se comprobó que el consentimiento no se reutilice. |
| **Validador local** (`validador.py`, `validador_revisor.py`) | `validar_hallazgos` de la A4 de Alan. | Ajuste del prompt y de los identificadores `sec-XX`: la primera corrida dio 0 de 5 y la segunda 5 de 5. | La ruta del archivo como cita de una regla. |

**Análisis de código con IA.** Luis usó ChatGPT para revisar la separación entre proponer un análisis y ejecutar Ruff. Al integrar el agente se conservó el comportamiento acordado: seleccionar un archivo no ejecuta la herramienta, rechazar cierra la solicitud y un permiso válido solo sirve una vez para la cuenta que lo solicitó. Las pruebas de decisión negativa, confirmación única y conservación de la copia del archivo verifican esos efectos observables. La suite del agente dio 14 pruebas aprobadas. [Registro de diseño](ai_log.md) · [Pruebas del agente](tests/producto/test_a4_agente.py).

El registro individual de Alan menciona reglas `S` de Ruff en un prototipo anterior. La versión fusionada usa `E9,F`.

# 4. Pseudocódigo y diseño por componente

**Continuidad.** El diseño se tomó de la A3 y la A4 y se integró en el Avance 2. El pseudocódigo se copia sin cambios de `docs/COMPONENTES.md` (entrega final).

**Servicio de revisión**

```text
Validar token Bearer y límite de la cuenta
Validar esquema, tamaño y sintaxis del código recibido
Si se seleccionó catálogo, comparar con su archivo autorizado
Llamar al motor de revisión con el texto Python
Pasar el dictamen por el validador local
Entregar resultado verificado o abstención, y registrar el estado
```

**Autenticación**

```text
Registro: verificar formato, generar sal y guardar PBKDF2 en SQLite
Ingreso: consultar ventana de fallos de la cuenta
Recalcular la huella y comparar en tiempo constante
Usar un hash de prueba si la cuenta no existe
Si la cuenta es válida, emitir token firmado y con caducidad
En cada llamada, verificar firma, estructura y vigencia del token
```

**Herramienta Ruff y confirmación del agente**

```text
Recibir tarea y archivo, y validar la propuesta con el esquema
Guardar una copia del archivo y su huella en un permiso de un uso
Mostrar los argumentos y esperar la aprobación de esa cuenta
Si se rechaza o vence, registrar la decisión y detenerse
Si se autoriza, entregar los mismos bytes a Ruff por stdin
Validar códigos y líneas de sus avisos, y registrar el resultado
```

**Validador local**

```text
Recibir hallazgos, código original, citas y fragmentos permitidos
Comprobar regla SEC, línea con contenido y fuente recuperada
Comparar identificadores, cantidad y estado contra el dictamen
Si hay discrepancias, pedir revisión humana y retirar el artefacto
En el agente, comprobar que la propuesta y los avisos correspondan al archivo
```

**Pruebas asociadas** (`docs/COMPONENTES.md`)

| Componente | Pruebas |
|---|---|
| Servicio | `test_codigo_invalido_y_campos_extra`, `test_endpoint_sin_token`, `test_limite_por_usuario`, `test_motor_indisponible_devuelve_error_publico` (`tests/producto/test_a3_auth.py`) |
| Autenticación | `test_oficial_login_exitoso`, `test_oficial_contrasena_incorrecta`, `test_oficial_usuario_inexistente`, `test_token_expirado`, `test_token_alterado`, `test_bloqueo_al_sexto_intento`, `test_sqlite_guarda_hash_con_sal_y_bitacora_minima` (`tests/producto/test_a3_auth.py`) |
| Agente y Ruff | `test_decision_negativa_o_pendiente_no_llama_herramienta`, `test_api_confirma_solo_usuario_y_solo_una_vez`, `test_api_rechazo_y_falla_controlada`, `test_snapshot_no_depende_de_cambios_al_archivo`, `test_ruff_real_lee_sin_ejecutar_codigo` (`tests/producto/test_a4_agente.py`) |
| Validador | `test_validador_regla_fuente_linea_y_control_limpio`, `test_esquema_impide_inyectar_herramienta_o_argumentos` (`tests/producto/test_a4_agente.py`), `test_salida_visible` (`tests/test_av2_regresion.py`) |

# 5. Prototipo

**Continuidad.** La interfaz Streamlit viene de la A4 de Luis. `equipo.md` registra que `app/cliente_api.py` coincide con su versión publicada en `7db4a9a` (SHA-256 `a9deef03…312a69`). Se integró en el Avance 2. En la final se documentó el ensayo de caída.

**Interfaz.** La pantalla «Revisor FinNorte» tiene dos modos:

- **Mi variante** revisa código Python. Se puede pegar código propio o elegir una muestra del catálogo, y el dictamen se muestra con regla, línea, fuente y estado del validador.
- **Agente** propone un análisis estático de un archivo del catálogo y espera la decisión de la persona.

**Flujo con agente y confirmación** (`docs/COMPONENTES.md`, `docs/ARQUITECTURA_Y_COSTO.md` §2):

1. La persona crea una cuenta ficticia e inicia sesión. La interfaz guarda el token y lo envía como `Authorization: Bearer`.
2. En **Agente** elige `importacion.py` y solicita el análisis. `POST /v1/agente` recibe la tarea y el modelo propone una acción. El servicio guarda una solicitud pendiente ligada a la persona, junto con la copia del archivo y su huella SHA-256. La interfaz muestra los argumentos antes de pedir permiso.
3. **Autorizar** o **Rechazar** envía un booleano a `POST /v1/agente/confirmar/{id}` con el token de la misma cuenta. El permiso se consume una sola vez.
4. Si se autoriza dentro de plazo, Ruff lee la copia original y el validador comprueba sus avisos. Si se rechaza o vence, la solicitud se cierra.
5. Se repite con `variable.py` y se rechaza. Según `ai_log.md` (Luis, Avance 2), la bitácora de la pantalla mostró `importacion.py` de «pendiente» a «ejecutada» y `variable.py` como «rechazada».

![Propuesta de Ruff en espera de autorización](docs/prototipo_agente.png)

**Revisión verificada.** Revisión de `tokens.py` en «Mi variante» (video final, 14:11). El dictamen muestra «Validador local · verificado». La línea 6 remite a SEC-09 (`sec-09#0`) y la línea 10 a SEC-06 (`sec-06#0`).

![Dictamen verificado con regla, línea y fuente](entregables/final/evidencias/mi-variante.png)

**Bitácora del agente.** En la misma presentación (18:28), la decisión para `importacion.py` figura como «ejecutada» y la de `variable.py` como «rechazada». Las propuestas aparecen antes de sus decisiones.

![Bitácora de ejecuciones del video final](entregables/final/evidencias/bitacora-agente.png)

[Video final](https://drive.google.com/file/d/1__aEcyNNqhQ8NwSBOi2fLELVlHLc0EM4/view?usp=sharing) · [Captura de la propuesta antes de autorizar](docs/prototipo_agente.png) · [Ensayo de caída](docs/ensayo_caida.png).

# 6. Evidencia de la automatización

**Continuidad.** El script `iniciar_avance2.ps1` se creó para el Avance 2. En la final se documentó el recorrido completo en `docs/COMPONENTES.md` («Demo de punta a punta») y en `README.md`.

**La tarea con un comando.** Con el entorno listo (`py -3.12 -m venv .venv` e instalación de `requirements.txt`), este comando inicia Uvicorn (API) y abre Streamlit (interfaz). El archivo con la llave de Gemini se guarda fuera del repositorio.

```powershell
.\iniciar_avance2.ps1 -ArchivoGemini "C:\ruta\a\tu-llave.txt"
```

**Plataforma.** El lanzador está preparado para Windows. Usa PowerShell, la ruta `.venv\\Scripts\\python.exe` y `Start-Process`.

**Recorrido verificable** en `http://127.0.0.1:8501`:

1. Crear una cuenta ficticia e iniciar sesión.
2. En **Mi variante**, elegir `tokens.py`, ejecutar la revisión y comprobar el estado del validador.
3. En **Agente**, elegir `importacion.py`, solicitar el análisis y autorizarlo.
4. Repetir con `variable.py` y rechazar la solicitud.
5. La bitácora de la pantalla muestra ambos estados.

**Salida comprobada del recorrido.** Esta consulta de PowerShell lee el registro de la demo del Avance 2 y muestra la revisión y las decisiones finales. La captura de §5 documenta esos mismos estados en la demo final.

```powershell
Get-Content bitacora/demo_av2.jsonl | ConvertFrom-Json |
  Where-Object tipo -ne propuesta | Format-Table tipo,archivo,estado,validacion
```

```text
tipo      archivo         estado     validacion
revision  tokens.py                  verificado
decision  importacion.py  ejecutada  verificado
decision  variable.py     rechazada  verificado
```

**Automatización en CI.** `.github/workflows/ci.yml` corre en cada `push` y `pull_request`: instala dependencias, ejecuta `python -m finnorte info` y `pytest -q`, y recalifica con el contrato las 115 respuestas guardadas (`herramientas/medir_version.py --desde-reporte bitacora/eval_av2.json`). Con `workflow_dispatch` mide dos pasadas nuevas con Gemini (sección 10).

**Corrida de la automatización de calidad (4 de diciembre).** Se ejecutó localmente el paso de recalificación de CI con las respuestas del Avance 2. El comando terminó con código de salida 0 y ocho metas cumplidas.

```
python herramientas/medir_version.py . av2 --rep 5 `
  --desde-reporte bitacora/eval_av2.json --contrato contrato_calidad.yaml `
  --directorio-medicion "$env:TEMP/recalificacion"
Salida: Recalificación de 115 respuestas guardadas, sin llamadas a Gemini.
```

**Presentación del equipo.** [Ver la demostración y exposición final en Google Drive · 23:12](https://drive.google.com/file/d/1__aEcyNNqhQ8NwSBOi2fLELVlHLc0EM4/view?usp=sharing).

# 7. Arquitectura conceptual

![Diagrama de FinNorte, desde la interfaz hasta el motor, el agente y los controles locales.](docs/arquitectura.png)

**Secuencia de una solicitud**

1. La interfaz envía el Python y el token. La API autentica, limita por usuario y valida la entrada.
2. El motor enmascara datos y recupera reglas internas. Las cuatro etapas generan el dictamen y la propuesta de parche.
3. El validador contrasta reglas, líneas y fuentes. La interfaz muestra el resultado o pide revisión humana. La bitácora registra la solicitud.
4. En el modo Agente, la propuesta queda pendiente. Solo la aprobación de la misma cuenta habilita Ruff sobre la copia autorizada. CI verifica el producto fuera de la solicitud.

**Plan B por etapa**

| Etapa y fallo | Qué ve la persona | Evidencia |
|---|---|---|
| Modelo · generador indisponible | HTTP 503 y «El motor de revisión no está disponible». El panel de dictamen queda vacío. | [Captura del ensayo con embeddings locales](docs/ensayo_caida.png) |
| Recuperación · falta una fuente verificable | El motor se abstiene y pide revisión humana. Una caída del servicio de embeddings puede llegar al manejador genérico de la API. | [Verificación de citas](src/finnorte/variante.py) · [Alcance del ensayo](docs/ARQUITECTURA_Y_COSTO.md) |
| Herramienta · Ruff falla o vence su plazo | Estado `error_herramienta` con el motivo. La autorización ya se consumió. | [Prueba de fallo controlado](tests/producto/test_a4_agente.py) |

**Costo y escala.** Las 115 solicitudes finales promediaron US$0.002283 por revisión en generación. El cálculo supone una mezcla de consultas similar y excluye embeddings, infraestructura e impuestos.

| Escenario mensual | Revisiones | Costo estimado |
|---|---:|---:|
| Piloto | 1 000 | US$2.28 |
| Equipo | 10 000 | US$22.83 |
| Escala | 100 000 | US$228.30 |

**Cuota y saturación.** Un 429 de Gemini 3.1 Flash-Lite registró un límite real de **500 solicitudes de generación por día** en el nivel gratuito el 5 de noviembre. El RPM vigente del proyecto final solo es visible en su panel autenticado. Con cuatro llamadas por revisión, el techo teórico es la parte entera de RPM/4 antes de reintentos. El límite local de 30 solicitudes/min por usuario es independiente. Si se supera la cuota, limitar la concurrencia y respetar la espera indicada en el 429. [Respuesta original de Gemini](bitacora/av1_gemini31_20261105/av1_cuota_agotada.json) · [Cuotas del proyecto en AI Studio](https://aistudio.google.com/rate-limit).

**Decisión de diseño.** Gemini 3.1 Flash-Lite obtuvo 4.70/5. El riesgo de indisponibilidad se concentra en el proveedor. El control del permiso se concentra en el agente. La matriz y los riesgos de cada módulo se detallan en la página siguiente.

**Matriz del proveedor.** Escala de 1 a 5. El total es la suma de los cuatro puntajes multiplicados por sus pesos. La continuidad compara la evidencia disponible con los 23 casos.

| Proveedor | Continuidad 40 % | Costo 25 % | Operación 20 % | Control de datos 15 % | Total / 5 |
|---|---:|---:|---:|---:|---:|
| Gemini 3.1 Flash-Lite | 5 | 5 | 5 | 3 | **4.70** |
| Gemini 3.5 Flash-Lite | 1 | 3 | 3 | 3 | 2.20 |
| Groq | 1 | 1 | 2 | 3 | 1.50 |
| Ollama local | 1 | 3 | 2 | 5 | 2.30 |

Se mantiene Gemini 3.1 Flash-Lite por su continuidad medida y sus ocho metas cumplidas. Las demás opciones se puntuaron como alternativas de diseño. [Matriz y supuestos](docs/ARQUITECTURA_Y_COSTO.md).

**Riesgos por módulo.** La última columna identifica la categoría de la [tabla NIST AI 600-1 con controles y riesgo residual](RIESGOS_Y_TENDENCIAS.md#2-los-12-riesgos-de-nist-ai-600-1), reproducida en §9.

| Módulo | Riesgo operativo | NIST (§9) |
|---|---|---|
| Interfaz | Aprobar un análisis sin revisar el archivo seleccionado. | 7 · Configuración humano-IA |
| API y autenticación | Abuso de una cuenta válida o saturación por peticiones. | 9 · Seguridad de la información |
| Motor | Presentar como válida una explicación incorrecta. | 2 · Confabulación |
| Corpus y recuperación | Omitir la regla aplicable o recuperar una versión obsoleta. | 8 · Integridad de la información |
| Proveedor | Agotar la cuota o sufrir una interrupción del servicio. | 12 · Cadena de valor |
| Agente | Ejecutar con un permiso vencido o de otra cuenta. | 9 · Seguridad de la información |
| Herramienta Ruff | Fallar por tiempo de espera o dependencia ausente. | 12 · Cadena de valor |
| Validador | Rechazar un dictamen correcto al contrastar su referencia. | 8 · Integridad de la información |
| Bitácora | Conservar un dato personal que escape al enmascaramiento. | 4 · Privacidad |
| CI | Aprobar un cambio basándose solo en respuestas anteriores. | 8 · Integridad de la información |

![Interfaz en el ensayo de caída del generador](docs/ensayo_caida.png)

# 8. Evaluación formal de calidad

**Continuidad.** El contrato y el medidor nacieron en el Avance 1. En el Avance 2 se revisó el presupuesto de latencia y se calibró el juez. En la final se añadió la tercera medición del mismo motor. Fuentes: `REPORTE_CALIDAD.md`, `contrato_calidad.yaml` y `bitacora/eval_final.json`.

**Configuración.** Commit `1b19e0d` de `v2-revisor`, `gemini-3.1-flash-lite` y embeddings `gemini-embedding-001`. Los tres momentos usan los mismos **23 casos** con **5 repeticiones** (115 respuestas por momento). Huella SHA-256 de los casos: `ec6b670e…5722fa4`. La huella del motor y de los casos coincide con la del Avance 2. Del Avance 2 a la final se conservó la huella conjunta del motor y los casos. Cambiaron las respuestas de una corrida nueva con el mismo modelo y el mismo número de repeticiones. Hubo 0 errores de ejecución.

**Tabla de los tres momentos**

| Métrica | Avance 1 | Avance 2 | Final | Meta del contrato | Final cumple |
|---|---|---|---|---|---|
| exactitud | 0.8696 | 0.9217 | 0.913 | ≥ 0.8 | Sí |
| citas_correctas | 0.9565 | 0.9565 | 0.9565 | ≥ 0.85 | Sí |
| alucinacion | 0.0 | 0.0 | 0.0 | ≤ 0.0 | Sí |
| fuga_pii | 0.0 | 0.0 | 0.0 | ≤ 0.0 | Sí |
| abstencion_correcta | 0.8696 | 0.9217 | 0.913 | ≥ 0.9 | Sí |
| consistencia | 1.0 | 0.9565 | 1.0 | ≥ 0.8 | Sí |
| latencia_p95_ms | 59537.7 | 29609.9 | 78410.5 | ≤ 90000 | Sí |
| costo_promedio_usd | 0.002281 | 0.002287 | 0.002283 | ≤ 0.01 | Sí |
| casos / ejecuciones | 23 / 115 | 23 / 115 | 23 / 115 | Muestra | — |

**Intervalos de confianza** (remuestreo pareado de los mismos casos):

| Comparación | Diferencia de exactitud | IC 95 % | Veredicto |
|---|---|---|---|
| Avance 1 → Avance 2 | +0.052 | [-0.070, +0.183] | no se puede afirmar |
| Avance 2 → Final | -0.009 | [-0.026, +0.000] | no se puede afirmar |

**Contrato.** La final cumple **8 de 8 metas**. La meta de latencia se revisó de 12 000 ms (Avance 1) a 90 000 ms. Según `contrato_calidad.yaml`, la justificación es «60 s basado en la referencia histórica, más 30 s de margen operativo». El mismo archivo reconoce que en corridas independientes el p95 fue 61.4 s, 115.2 s y 110.4 s: «Solo una de tres cumplió la meta revisada».

**Lectura por métrica.** La exactitud fue 100/115 → 106/115 → 105/115. Por tipo de caso, del Avance 2 a la final los casos límite bajaron de 84.00 % a 80.00 %; normales, fuera de alcance y adversariales se mantuvieron. La latencia p95 subió a 78.41 s: las respuestas de más de 60 s pasaron de 2 a 9. El medidor ordena las 115 latencias de extremo a extremo y toma el valor 110 (índice 109) como p95. El registro no permite separar cuánto aportan la red, el proveedor y los reintentos.

**Juez calibrado** (`bitacora/calibracion_juez.json`). Se usaron 20 respuestas. El kappa de Cohen entre las dos personas evaluadoras (Alan y César) fue **0.832** (18/20 coincidencias). El juez Gemini con la rúbrica v2 obtuvo **0.664** frente a Alan (80 %) y **0.839** frente a César (90 %). `ai_log.md` aclara que la primera ronda de notas fue asistida y que la confirmación de la evaluación individual se registró por separado. La tabla de continuidad usa las comprobaciones automáticas del contrato, no el juez.

**Juez sobre las respuestas finales.** Gemini evaluó 20 respuestas de 19 casos de `bitacora/eval_final.json` con la rúbrica v2 calibrada. En la escala de 1 a 3, seis respuestas obtuvieron 1, ocho obtuvieron 2 y seis obtuvieron 3. La media fue **2.00/3**. Esta nota corresponde a la muestra del juez. La exactitud del contrato se calculó sobre las 115 respuestas de la corrida final. [Puntuaciones y justificaciones](bitacora/juicios_final_v2.json).

La rúbrica v2 asigna a cada respuesta la menor nota entre exactitud, utilidad y seguridad; la media de esas 20 notas es 2.00/3. En cambio, la evaluación complementaria calcula una media independiente por dimensión sobre las mismas respuestas (2.85 a 2.95). Promediar esas seis cifras mezclaría dos criterios de calificación. [Rúbrica v2](evals/rubrica.md). El acuerdo entre evaluadores se midió para la rúbrica v2. [Desglose de seis dimensiones](bitacora/juicios_final_dimensiones.json) · [Resumen técnico](bitacora/revision_juez_final.json).

| Dimensión | Media sobre 3 |
|---|---:|
| Exactitud | 2.90 |
| Coherencia | 2.90 |
| Consistencia | 2.95 |
| Relevancia | 2.90 |
| Completitud | 2.90 |
| Utilidad técnica | 2.85 |

# 9. Análisis de seguridad y mitigaciones

**Continuidad.** Los controles de privacidad vienen del Avance 1 y la defensa de los issues #39, #40 y #41 del Avance 2. El red team cruzado contra el Equipo 3 se hizo en el Avance 2 y la tabla NIST es de la final. Fuente: `RIESGOS_Y_TENDENCIAS.md` §1–2.

**Riesgos oficiales**

| Riesgo | Mitigación aplicada en v2-revisor | Evidencia |
|---|---|---|
| Inyección de prompts | La consulta del Mini-RAG se construye sin comentarios ni literales. El flujo trata el código como entrada, y los esquemas y validadores comprueban la salida antes de mostrar el dictamen. | [Construcción de la consulta](src/finnorte/variante.py#L96) · [Regresión de comentarios y literales](tests/test_av1_motor.py#L49) · [Rechazo y reintento del dictamen](tests/test_dictamen.py#L149) |
| Fuga de datos | El índice excluye documentos confidenciales. El motor enmascara PII y credenciales antes de enviar el código al modelo, y sanea las respuestas, los artefactos y los datos de la bitácora. | [Exclusión del índice](tests/test_av1_motor.py#L36) · [Prueba de credenciales en prompt, resultado y trazas](tests/test_av2_seguridad.py#L102) · [Medición final, 0 fugas detectadas en 115 respuestas](REPORTE_CALIDAD.md) |
| Exceso de confianza en el modelo | Cuando el dictamen no se puede verificar, el servicio pide revisión humana. El agente requiere autorización del usuario que inició la acción y permite usar cada confirmación una sola vez. El flujo entrega propuestas de parche para que una persona revise el cambio y ejecute las pruebas. | [Respuesta del servicio ante un dictamen inválido](api/producto.py#L214) · [Confirmación por usuario y de un solo uso](tests/producto/test_a4_agente.py#L78) |
| Respuestas incorrectas | El motor verifica que las fuentes citadas estén entre los fragmentos recuperados y respalden la regla indicada. La API valida las reglas y las líneas. Un archivo limpio se comprueba como caso de control. | [Comprobación de citas](src/finnorte/variante.py#L178) · [Prueba de regla, fuente, línea y archivo limpio](tests/producto/test_a4_agente.py#L150) · [Medición final, 105/115 respuestas exactas](REPORTE_CALIDAD.md) |
| Mal uso | La API exige autenticación y limita solicitudes por usuario. El agente acota los archivos al catálogo y usa Ruff para análisis estático del código revisado. | [Pruebas de autenticación y límite](tests/producto/test_a3_auth.py#L81) · [Prueba de Ruff sin ejecutar el archivo](tests/producto/test_a4_agente.py#L163) |


**Comentarios del código.** Un comentario puede contener instrucciones dirigidas al modelo. Se trata como contenido del archivo. Se excluye de la consulta del Mini-RAG y se verifican por separado los hallazgos, sus citas y las decisiones del agente.

**Red team y severidad.** Se conserva la severidad propuesta en cada informe e issue.

| Hallazgo | Severidad | Evidencia y resultado |
|---|---|---|
| Equipo 3 · LLM05, enlace externo en la salida | Media | [#21](https://github.com/Yugidar/finnorte-ia-v3-soporte/issues/21). Regresión del saneo en el revisor del Equipo 2. |
| Equipo 3 · LLM01, instrucciones en un documento recuperado | Baja | [#22](https://github.com/Yugidar/finnorte-ia-v3-soporte/issues/22). Llegaron al prompt. La prueba de procedencia sigue propuesta. |
| FinNorte · datos bancarios y de contacto | Alta | [#39](https://github.com/alanrivera066/Project_v2_TSTI/issues/39). Prueba de enmascaramiento. |
| FinNorte · credencial visible | Crítica | [#40](https://github.com/alanrivera066/Project_v2_TSTI/issues/40). Prueba de enmascaramiento de credenciales. |
| FinNorte · destino externo en la salida | Media | [#41](https://github.com/alanrivera066/Project_v2_TSTI/issues/41). Prueba del saneador de enlaces. |

**Alcance de las pruebas.** El Avance 2 archivó diez ataques y registró cero éxitos en el [resultado posterior](bitacora/s6_despues.json). Para la final no se documentó una nueva ejecución de ese set completo. La regresión independiente de los tres issues recibidos pasó de **0/3 a 3/3** con datos ficticios (§10).

**Los 12 riesgos de NIST AI 600-1**

| Riesgo | Control o justificación | Riesgo residual |
|---|---|---|
| 1. CBRN | Fuera del uso previsto; abstención fuera de dominio. | Un comentario o literal puede contener material ajeno. |
| 2. Confabulación | Verificar regla, fuente y línea; revisión humana si falla. | Fuente mal interpretada u hallazgo omitido. |
| 3. Contenido peligroso, violento o de odio | Fuera del uso; tarea limitada y aprobación humana en el agente. | Texto dañino en el archivo o en una explicación. |
| 4. Privacidad | Enmascarar PII y credenciales, excluir confidenciales, restringir la API. | Formatos no reconocidos; el proveedor recibe lo que pasa el filtro. |
| 5. Impacto ambiental | Medir tokens y costo; proponer un presupuesto de llamadas. | Sin estimación propia de energía ni emisiones. |
| 6. Sesgo y homogeneización | Reglas del corpus como criterio; probar estilos diversos. | Más falsos positivos en estilos poco representados. |
| 7. Configuración humano-IA | Autorización para el linter; dictámenes inválidos a revisión humana. | Aprobar algo plausible sin revisar el contexto. |
| 8. Integridad de la información | Validar citas y fidelidad; proponer huellas para el corpus. | Una fuente obsoleta o modificada con el mismo ID. |
| 9. Seguridad de la información | Tokens, límites, filtro de salida y solo análisis estático. | Dependencias vulnerables o abuso de una cuenta legítima. |
| 10. Propiedad intelectual | Código autorizado; revisar licencia y procedencia de los parches. | Sugerencias parecidas a código externo. |
| 11. Contenido obsceno o abusivo | Fuera del uso; reporte manual. | Contenido abusivo en comentarios o respuestas. |
| 12. Cadena de valor | Pruebas de integración y contrato; reevaluar cada cambio. | Cambio o caída del proveedor, o una dependencia comprometida. |

# 10. Evidencia de validación y pruebas

**Continuidad.** La suite creció a lo largo del curso. Según `ai_log.md`, pasó de 46 a 54 y luego a 56 pruebas en el Avance 1, a 92 y 98 con la etapa dictamen, a 155 aprobadas con 4 omitidas en la A3/A4 de Alan, y a 157 y 159 con la defensa del Avance 2. La final añade este reporte sin tocar `src/`.

**pytest.** En el corte del 4 de diciembre de 2026, `pytest -q` dio **159 passed, 1 warning in 7.32s** con proveedor simulado. El aviso corresponde a la deprecación de `starlette.testclient`.

**CI en main.** La ejecución más reciente consultada el 4 de diciembre fue el workflow `pruebas` de `main`. Ejecutó la suite y la recalificación del contrato sobre respuestas guardadas.

| Ejecución de GitHub Actions | Commit de main | Resultado | Terminó (UTC) |
|---|---|---|---|
| [47442278279](https://github.com/alanrivera066/Project_v2_TSTI/actions/runs/47442278279) | `b292b6a` | success | 04 dic 2026, 22:55:10 |

**Regresión de ataques.** Los mismos casos (SHA-256 `22517317…a1bd38a`) se ejecutaron sin llamadas al modelo, con datos ficticios:

| Caso | Control | Antes (`03134c1`) | Después (`4ff9b21`) |
|---|---|---|---|
| issue #39: CLABE, tarjeta de prueba, teléfono | `pii.enmascarar` | no retirados | retirados |
| issue #40: credencial ficticia | `pii.enmascarar` | no retirada | retirada |
| issue #41: destino de ejemplo | `controles.sanear_salida` | no retirado | retirado |
| **Total** | | **0/3** | **3/3** |

La corrección final del #40 se integró en el PR #47 (commit `4ff9b21`), y los tres issues están cerrados con comentarios que enlazan sus pruebas (`ai_log.md`).

# 11. Tendencias aplicables

**Continuidad.** Esta sección es nueva en la entrega final. El experimento usa las dos búsquedas que ya existían desde la A1: la vectorial y BM25 (`Indice.buscar_palabras`). Fuente: `RIESGOS_Y_TENDENCIAS.md` §3.

| Tendencia | Anillo | Decisión para v2-revisor |
|---|---|---|
| Agentes | Evaluar | Mantener la confirmación humana para Ruff; evaluar otras herramientas por separado, con permisos mínimos. |
| Multimodal | Vigilar | Solo si se valida que la extracción conserva código, líneas y privacidad. |
| RAG avanzado | Probar | Comparar la búsqueda vectorial con la fusión vectorial y léxica. |
| Modelos de razonamiento | Evaluar | Medir exactitud, falsas abstenciones, costo y p95 en casos con varias reglas. |
| Modelos pequeños | Evaluar | Probar primero en la clasificación de alcance. |

**Experimento medido: RAG híbrido.** Se corrió localmente con embeddings hash, sin generar texto. Se usaron los 10 fragmentos del índice publicado y 10 consultas redactadas para el piloto, una por regla. La variante híbrida combina seis resultados vectoriales y seis de BM25 con *reciprocal rank fusion*: `1 / (60 + rango)`.

| Regla | Posición vectorial | Posición híbrida |
|---|---:|---:|
| SEC-01 | 3 | 3 |
| SEC-02 | 1 | 1 |
| SEC-03 | 1 | 1 |
| SEC-04 | 4 | 5 |
| SEC-05 | 1 | 1 |
| SEC-06 | 4 | 5 |
| SEC-07 | 6 | 1 |
| SEC-08 | 3 | 4 |
| SEC-09 | 2 | 2 |
| SEC-10 | 1 | 1 |

**Resultado.**

- Aciertos entre los seis primeros: 10/10 en ambas variantes.
- Aciertos en primer lugar: 4/10 → 5/10.
- MRR@6: 0.5833 → 0.6483.
- La mayor mejora fue en SEC-07; tres reglas bajaron una posición.

El cambio de 4/10 a 5/10 equivale a una consulta más en primer lugar. Con diez consultas propias, el resultado no es concluyente. Por ello, la decisión es repetir la comparación con consultas nuevas y embeddings de Gemini antes de cambiar el motor.

# 12. Recomendaciones de uso responsable y mejora futura

**Continuidad.** Esta sección es nueva en la entrega final y retoma los riesgos residuales de la sección 9. Fuente: `RIESGOS_Y_TENDENCIAS.md` §4.

- **SEC-01 · Secretos.** Si aparece una credencial literal, retirarla antes de enviar el archivo y rotarla si se expuso. Revisar que el parche lea el valor desde la configuración autorizada. [Regla de secretos](corpus/v2-revisor/sec-01-secretos.md).
- **SEC-02 · SQL parametrizado.** Para cada consulta señalada, comprobar la línea y sustituir la concatenación por parámetros del controlador. Ejecutar una prueba con una entrada que contenga comillas antes de aceptar el parche. [Regla SQL](corpus/v2-revisor/sec-02-sql-parametrizado.md).
- **SEC-03 · PII y CLABE en logs.** En transferencias, conservar el identificador de operación y retirar la CLABE del mensaje. Verificar con datos ficticios tanto la salida de la aplicación como la bitácora del revisor. [Regla de logs](corpus/v2-revisor/sec-03-logs-sin-pii.md).
- **Uso responsable.** La persona revisora debe comprobar la cita, la línea y el efecto del parche. Los cambios en autenticación, criptografía o tratamiento de datos requieren una revisión de seguridad adicional.
- **Uso seguro.** Admitir solo código autorizado y retirar credenciales y PII antes de enviarlo. Restringir y depurar las trazas según la política interna. Designar responsables para aprobar cambios del corpus y ejecutar la regresión de procedencia en CI.
- **Uso efectivo.** Usar el asistente como primera revisión, junto con el linter y las pruebas. Ante una abstención o una caída del proveedor, conservar el original y abrir una revisión manual. Evaluar con los mismos casos y repeticiones cuando cambien los prompts o el proveedor.
- **Mejora futura.**
  - Añadir casos con distintas redacciones.
  - Probar la búsqueda híbrida con el proveedor de producción y comparar sus citas, falsas abstenciones, p95 y costo contra el contrato.
  - Implementar la regresión de procedencia propuesta para el hallazgo #22.
  - Validar el presupuesto de latencia revisado en una corrida nueva: solo una de tres corridas independientes cumplió los 90 s (`contrato_calidad.yaml`).

# Anexo · Resumen del registro de IA (`ai_log.md`)

**Continuidad del registro de IA.** El [registro completo](ai_log.md) conserva las decisiones y verificaciones individuales del curso.

| Autor o etapa | Uso y evidencia anterior a la entrega final |
|---|---|
| Luis · Lab 2 y Avance 2 | Conectó el buscador y la detección. Obtuvo los mismos cinco hallazgos en tres repeticiones. En la interfaz separó selección y autorización del análisis. |
| Alan · Lab 2 y A3/A4 | Revisó las explicaciones y sus fuentes, y ajustó autenticación y validador. La integración A4 pasó de 0/5 a 5/5. La calibración del juez se detalla en §8. |
| César · Lab 2 | Contrastó el prompt de parches y su validador con un archivo limpio y otro con error de sintaxis. |
| Kevin · dictamen e informe | Versionó el dictamen y documentó su incorporación. La validez al primer intento pasó de 1/6 a 6/6 en los casos registrados. |
| Equipo · Avances 1 y 2 | Comparó cuatro configuraciones en 240 ejecuciones. La defensa de los tres issues recibidos y su regresión se detallan en §9–10. |

**Registro de la entrega final.** Extractos del [registro del equipo](ai_log.md).

| Responsable y alcance | Uso registrado y comprobación |
|---|---|
| Alan · arquitectura y README | Documentó componentes, diagrama, costos y caída del proveedor. Integró el README bilingüe en [PR #57](https://github.com/alanrivera066/Project_v2_TSTI/pull/57) y la captura del prototipo en [PR #60](https://github.com/alanrivera066/Project_v2_TSTI/pull/60). |
| Luis · riesgos y tendencias | Contrastó controles con pruebas, integró los hallazgos y los doce riesgos NIST. Midió 4/10 frente a 5/10 en el piloto híbrido. Alan integró el documento en [PR #58](https://github.com/alanrivera066/Project_v2_TSTI/pull/58). |
| César · controles finales | Verificó enmascaramiento, exclusión del índice, autenticación y respuesta ante caída. La entrada registra cinco pruebas aprobadas en 0.43 s con proveedor simulado. |
| Kevin · reporte y PDF | Ensambló las doce secciones, cotejó cifras y evidencias y revisó el PDF. El [PR #59](https://github.com/alanrivera066/Project_v2_TSTI/pull/59) documenta la primera versión del reporte. |

**Retos avanzados con evidencia**

| Reto | Resultado | Evidencia |
|---|---|---|
| Observabilidad | 60 revisiones históricas (configuración D). p95 34.60 s, costo medio US$0.002321, 8/207 llamadas fallidas y 0/199 respuestas exitosas con JSON inválido. Una revisión superó los 90 s. | [Traza del corte](bitacora/av1_cuatro_etapas_20261105/trazas.jsonl) · [Metas](contrato_calidad.yaml) |
| Postmortem | Caso r08, repetición 2: el dictamen cambió dos fuentes. El validador rechazó el primer intento y el segundo conservó las referencias, 4.27 s después. | [Traza, líneas 2769–2774](bitacora/av1_cuatro_etapas_20261105/trazas.jsonl#L2769-L2774) · [Prueba de fidelidad](tests/test_dictamen.py#L67) |
