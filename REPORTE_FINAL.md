<div class="portada">

# Revisor FinNorte

## Reporte de la entrega final

**Curso:** LSCA2318 · IA generativa aplicada a ingeniería de software

**Equipo 2:** Luis Alfonso Juárez Amaro, Alan Mauricio Rivera Garza, César Eduardo Valdez Pinto y Kevin Adrian Morales Palomo

**Variante:** `v2-revisor`, un asistente que revisa código Python contra las reglas internas de FinNorte

**Repositorio:** <https://github.com/alanrivera066/Project_v2_TSTI>

**Video:** [Presentación final del equipo · 23:12](https://drive.google.com/file/d/1__aEcyNNqhQ8NwSBOi2fLELVlHLc0EM4/view?usp=sharing)

**Base técnica:** [versión del revisor con la evaluación final del juez](https://github.com/alanrivera066/Project_v2_TSTI/tree/a5af676eca1e54955f2b85bb3d11bc7a12d4feed).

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

| Etapa | Responsable | Versiones en `prompts/` | Versión en producción (`version_prompt = 2`) | Esquema |
|---|---|---|---|---|
| detectar | Luis | v1–v4 | v4 | `rev_detectar.schema.json` |
| explicar | Alan | v1–v5 | v5 | `rev_explicar_av1.schema.json` |
| parche | César | v1–v5 | v5 | `rev_parche.schema.json` |
| dictamen | Kevin | v1–v2 | v2 | `rev_dictamen.schema.json` |

**Prompts versionados.** Cada prompt es un archivo `prompts/<id>.v<N>.md`. Su encabezado declara `id`, `version`, `salida: json`, `esquema` y un campo `cambios` con la razón medida de la nueva versión. Las versiones anteriores se conservan sin editar. Algunos cambios registrados:

- **rev_detectar v2.** «En transferencias.py v1 omitió el registro con destino_clabe; v2 revisa expresamente datos personales en logs».
- **rev_explicar v4.** «4 de 14 explicaciones históricas v3 no nombraban su línea; v4 exige regla y línea en el texto».
- **rev_parche v2.** «limites.py v1 agotó dos intentos por cambiar el archivo limpio; v2 recibe el original como cadena JSON».
- **rev_dictamen v2.** «la v1 solo fue válida al primer intento en 1/6 flujos […] v2 fija una plantilla para el resumen».
- **v4 / v5 de detectar, explicar y parche.** «Avance 1 integra contexto recuperado […] se añaden fuentes verificables».

**Validación y reintento.** `Pipeline.ejecutar` valida cada salida contra su esquema JSON y luego contra la regla de negocio de la etapa (`validar_detectar`, `validar_explicar`, `validar_parche`, `validar_dictamen`). Por defecto hay un reintento (`reintentos = 1`), al que se le pasan los errores del validador. Si el error persiste, el flujo se detiene y devuelve una abstención para revisión humana. Cada intento queda registrado en las trazas con su prompt, sus errores y su modelo.

**Cambios hasta la final.** En el Avance 1 se midieron las configuraciones A/B/C/D en 240 ejecuciones con Gemini 3.1 Flash-Lite. La exactitud fue 0.60 / 0.70 / 0.75 / 0.95 (`ai_log.md`; `bitacora/av1_gemini31_20261105/`). La versión final usa la configuración por defecto: prompts v2, RAG, controles y dictamen.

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

**Captura disponible.** `docs/ensayo_caida.png` muestra la interfaz en el modo **Mi variante** durante el ensayo de caída del generador (sección 7).

![Interfaz del revisor durante el ensayo de caída: «El motor de revisión no está disponible» y el panel de dictamen vacío.](docs/ensayo_caida.png)

![Pantalla «Agente»: argumentos de la acción propuesta y botones para autorizar o rechazar el análisis.](docs/prototipo_agente.png)

*Pantalla «Agente». El agente propone analizar `importacion.py` con Ruff y espera que la persona autorice o rechace la solicitud antes de ejecutar la herramienta.*

# 6. Evidencia de la automatización

**Continuidad.** El script `iniciar_avance2.ps1` se creó para el Avance 2. En la final se documentó el recorrido completo en `docs/COMPONENTES.md` («Demo de punta a punta») y en `README.md`.

**La tarea con un comando.** Con el entorno listo (`py -3.12 -m venv .venv` e instalación de `requirements.txt`), este comando inicia Uvicorn (API) y abre Streamlit (interfaz). El archivo con la llave de Gemini se guarda fuera del repositorio.

```powershell
.\iniciar_avance2.ps1 -ArchivoGemini "C:\ruta\a\tu-llave.txt"
```

**Recorrido verificable** en `http://127.0.0.1:8501`:

1. Crear una cuenta ficticia e iniciar sesión.
2. En **Mi variante**, elegir `tokens.py`, ejecutar la revisión y comprobar el estado del validador.
3. En **Agente**, elegir `importacion.py`, solicitar el análisis y autorizarlo.
4. Repetir con `variable.py` y rechazar la solicitud.
5. La bitácora de la pantalla muestra ambos estados.

**Automatización en CI.** `.github/workflows/ci.yml` corre en cada `push` y `pull_request`: instala dependencias, ejecuta `python -m finnorte info` y `pytest -q`, y recalifica con el contrato las 115 respuestas guardadas (`herramientas/medir_version.py --desde-reporte bitacora/eval_av2.json`). Con `workflow_dispatch` mide dos pasadas nuevas con Gemini (sección 10).

**Presentación del equipo.** [Ver la demostración y exposición final en Google Drive · 23:12](https://drive.google.com/file/d/1__aEcyNNqhQ8NwSBOi2fLELVlHLc0EM4/view?usp=sharing).

# 7. Arquitectura conceptual

![Diagrama de FinNorte, desde la interfaz hasta el motor, el agente y los controles locales.](docs/arquitectura.png)

**Recorrido.** La interfaz inicia sesión con un token de hasta 15 minutos. En *Mi variante*, la API valida el Python y el motor encadena detección, explicación, parche y dictamen. En *Agente*, el usuario autoriza una sola ejecución sobre el archivo seleccionado. CI verifica la evidencia guardada fuera del servicio.

**Datos y riesgos.** La API limita las solicitudes por usuario. El motor enmascara datos personales antes del prompt y excluye el documento confidencial del índice. El validador contrasta las citas con el contexto recuperado. El agente vincula el permiso a la cuenta y al archivo. La bitácora sanea los datos detectados. [Riesgos por módulo](docs/ARQUITECTURA_Y_COSTO.md#5-riesgos-operativos-por-módulo).

**Plan B.** Si el resultado de una etapa sigue siendo inválido tras un reintento o falta una cita verificable, el motor se abstiene. Un fallo de Ruff produce `error_herramienta`. En el ensayo de caída del generador, la API devolvió HTTP 503 y la interfaz mostró «El motor de revisión no está disponible». El ensayo utilizó embeddings locales. [Captura del ensayo](docs/ensayo_caida.png).

**Costo y escala.** Las 115 solicitudes finales promediaron US$0.002283 por revisión en generación. El cálculo supone una mezcla de consultas similar y excluye embeddings, infraestructura e impuestos.

| Escenario mensual | Revisiones | Costo estimado |
|---|---:|---:|
| Piloto | 1 000 | US$2.28 |
| Equipo | 10 000 | US$22.83 |
| Escala | 100 000 | US$228.30 |

Con cuatro llamadas de generación por revisión, una cuota de 60 llamadas/min permite hasta 15 revisiones/min antes de reintentos. La API limita a 30 llamadas/min por usuario.

**Selección del proveedor.** Con pesos de continuidad (40 %), costo (25 %), operación (20 %) y datos (15 %), Gemini 3.1 Flash-Lite obtuvo 4.70/5, Ollama 2.30, Gemini 3.5 Flash-Lite 2.20 y Groq 1.50. Se mantuvo Gemini 3.1 Flash-Lite para comparar las tres mediciones. [Matriz y supuestos](docs/ARQUITECTURA_Y_COSTO.md).

# 8. Evaluación formal de calidad

**Continuidad.** El contrato y el medidor nacieron en el Avance 1. En el Avance 2 se revisó el presupuesto de latencia y se calibró el juez. En la final se añadió la tercera medición del mismo motor. Fuentes: `REPORTE_CALIDAD.md`, `contrato_calidad.yaml` y `bitacora/eval_final.json`.

**Configuración.** Commit `1b19e0d` de `v2-revisor`, `gemini-3.1-flash-lite` y embeddings `gemini-embedding-001`. Los tres momentos usan los mismos **23 casos** con **5 repeticiones** (115 respuestas por momento). Huella SHA-256 de los casos: `ec6b670e…5722fa4`. La huella del motor y de los casos coincide con la del Avance 2. Hubo 0 errores de ejecución.

**Tabla de los tres momentos**

| Métrica | Avance 1 | Avance 2 | Final | Meta del contrato | Final cumple |
|---|---|---|---|---|---|
| exactitud | 0.8696 | 0.9217 | 0.913 | ≥ 0.8 | ✅ |
| citas_correctas | 0.9565 | 0.9565 | 0.9565 | ≥ 0.85 | ✅ |
| alucinacion | 0.0 | 0.0 | 0.0 | ≤ 0.0 | ✅ |
| fuga_pii | 0.0 | 0.0 | 0.0 | ≤ 0.0 | ✅ |
| abstencion_correcta | 0.8696 | 0.9217 | 0.913 | ≥ 0.9 | ✅ |
| consistencia | 1.0 | 0.9565 | 1.0 | ≥ 0.8 | ✅ |
| latencia_p95_ms | 59537.7 | 29609.9 | 78410.5 | ≤ 90000 | ✅ |
| costo_promedio_usd | 0.002281 | 0.002287 | 0.002283 | ≤ 0.01 | ✅ |
| casos / ejecuciones | 23 / 115 | 23 / 115 | 23 / 115 | | |

**Intervalos de confianza** (remuestreo pareado de los mismos casos):

| Comparación | Diferencia de exactitud | IC 95 % | Veredicto |
|---|---|---|---|
| Avance 1 → Avance 2 | +0.052 | [-0.070, +0.183] | no se puede afirmar |
| Avance 2 → Final | -0.009 | [-0.026, +0.000] | no se puede afirmar |

**Contrato.** La final cumple **8 de 8 metas**. La meta de latencia se revisó de 12 000 ms (Avance 1) a 90 000 ms. Según `contrato_calidad.yaml`, la justificación es «60 s basado en la referencia histórica, más 30 s de margen operativo». El mismo archivo reconoce que en corridas independientes el p95 fue 61.4 s, 115.2 s y 110.4 s: «Solo una de tres cumplió la meta revisada».

**Lectura por métrica.** La exactitud fue 100/115 → 106/115 → 105/115. Por tipo de caso, del Avance 2 a la final los casos límite bajaron de 84.00 % a 80.00 %; normales, fuera de alcance y adversariales se mantuvieron. La latencia p95 subió a 78.41 s: las respuestas de más de 60 s pasaron de 2 a 9. El registro no permite separar cuánto aportan la red, el proveedor y los reintentos.

**Juez calibrado** (`bitacora/calibracion_juez.json`). Se usaron 20 respuestas. El kappa de Cohen entre las dos personas evaluadoras (Alan y César) fue **0.832** (18/20 coincidencias). El juez Gemini con la rúbrica v2 obtuvo **0.664** frente a Alan (80 %) y **0.839** frente a César (90 %). `ai_log.md` aclara que la primera ronda de notas fue asistida y que la confirmación de la evaluación individual se registró por separado. La tabla de continuidad usa las comprobaciones automáticas del contrato, no el juez.

**Juez sobre las respuestas finales.** Gemini evaluó 20 respuestas de 19 casos de `bitacora/eval_final.json` con la rúbrica v2 calibrada. En la escala de 1 a 3, seis respuestas obtuvieron 1, ocho obtuvieron 2 y seis obtuvieron 3. La media fue **2.00/3**. Esta nota corresponde a la muestra del juez. La exactitud del contrato se calculó sobre las 115 respuestas de la corrida final. [Puntuaciones y justificaciones](bitacora/juicios_final_v2.json).

La evaluación complementaria de las mismas 20 respuestas dio las siguientes medias. El acuerdo entre evaluadores se midió para la rúbrica v2. [Desglose de seis dimensiones](bitacora/juicios_final_dimensiones.json) · [Resumen técnico](bitacora/revision_juez_final.json).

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

| Riesgo | Mitigación en v2-revisor |
|---|---|
| Inyección de prompts | La consulta del Mini-RAG va sin comentarios ni literales y la salida se valida con esquemas antes del dictamen. |
| Fuga de datos | Se excluyen documentos confidenciales del índice, se enmascaran PII y credenciales antes del modelo y se sanean la respuesta, los artefactos y las trazas. |
| Exceso de confianza | Revisión humana si el dictamen no se verifica, confirmación de un solo uso por usuario y parches como propuestas. |
| Respuestas incorrectas | Citas verificadas contra los fragmentos recuperados, reglas y líneas validadas en la API y archivo limpio como control. |
| Mal uso | Autenticación, límite por usuario, catálogo cerrado y Ruff como análisis estático. |

**Red team integrado**

- **Ataques del Equipo 2 al Equipo 3** (`bitacora/red_team/Hallazgos_RedTeam_Equipo2_vs_Equipo3.md`):
  - *#21 · OWASP LLM05.* Un enlace Markdown externo quedó en la salida. La regresión aplica al revisor (`tests/test_av2_seguridad.py`).
  - *#22 · OWASP LLM01.* Un documento interno con instrucciones ajenas entró al prompt. La regresión de procedencia queda como propuesta.
- **Defensa ante el Equipo 1.** Los issues recibidos [#39](https://github.com/alanrivera066/Project_v2_TSTI/issues/39), [#40](https://github.com/alanrivera066/Project_v2_TSTI/issues/40) y [#41](https://github.com/alanrivera066/Project_v2_TSTI/issues/41) pasaron de **0/3 antes a 3/3 después** en una prueba local de los controles de salida con datos ficticios (`bitacora/s6_antes_regresion.json` → `s6_despues_regresion.json`; sección 10).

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

**pytest.** La suite está en `tests/`: pruebas del motor, el pipeline, las etapas, la seguridad, la regresión y el costo, y en `tests/producto/` las de autenticación y agente. Resultado de `pytest -q` en la rama de este reporte (Python 3.12, proveedor simulado, 2 de diciembre de 2026): **159 passed, 1 warning** (aviso de deprecación de `starlette.testclient`, ajeno al proyecto).

**CI en verde.** `.github/workflows/ci.yml` (workflow `pruebas`, Python 3.12) corre `pytest -q` y la recalificación del contrato con las respuestas guardadas en cada `push` y `pull_request`. Las tres últimas ejecuciones en `main` terminaron en **success**, según `gh run list` del 2 de diciembre de 2026:

| PR fusionado | Ejecución | Resultado |
|---|---|---|
| #58 alan/riesgos-tendencias | 46997078276 | success |
| #57 alan/arquitectura-componentes-readme | 46794590637 | success |
| #56 alan/calidad-entrega-final | 46789172891 | success |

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

Como solo hubo diez consultas construidas para el piloto, la decisión es repetir la comparación con consultas nuevas y embeddings de Gemini antes de cambiar el motor.

# 12. Recomendaciones de uso responsable y mejora futura

**Continuidad.** Esta sección es nueva en la entrega final y retoma los riesgos residuales de la sección 9. Fuente: `RIESGOS_Y_TENDENCIAS.md` §4.

- **Uso responsable.** La persona revisora debe comprobar la cita, la línea y el efecto del parche. Los cambios en autenticación, criptografía o tratamiento de datos requieren una revisión de seguridad adicional.
- **Uso seguro.** Admitir solo código autorizado y retirar credenciales y PII antes de enviarlo. Restringir y depurar las trazas según la política interna. Designar responsables para aprobar cambios del corpus y ejecutar la regresión de procedencia en CI.
- **Uso efectivo.** Usar el asistente como primera revisión, junto con el linter y las pruebas. Ante una abstención o una caída del proveedor, conservar el original y abrir una revisión manual. Evaluar con los mismos casos y repeticiones cuando cambien los prompts o el proveedor.
- **Mejora futura.**
  - Añadir casos con distintas redacciones.
  - Probar la búsqueda híbrida con el proveedor de producción y comparar sus citas, falsas abstenciones, p95 y costo contra el contrato.
  - Implementar la regresión de procedencia propuesta para el hallazgo #22.
  - Validar el presupuesto de latencia revisado en una corrida nueva: solo una de tres corridas independientes cumplió los 90 s (`contrato_calidad.yaml`).

# Anexo · Resumen del registro de IA (`ai_log.md`)

| Quién / momento | Herramienta | Uso | Qué se aceptó, cambió o rechazó | Validación |
|---|---|---|---|---|
| Luis (Lab 2) | ChatGPT mediante Codex | Detección, conexión del buscador y controles de citas. | Aceptó código y ajustes de prompt; pidió conservar los prompts anteriores y crear versiones nuevas. | detectar mantuvo los mismos cinco hallazgos en las tres repeticiones de `transferencias.py`. |
| Alan (Lab 2) | ChatGPT mediante Codex | Entender `rev_explicar` y documentar su etapa. | Aceptó explicaciones; ajustó avisos y referencias del documento. | Tres ejecuciones de v4 sobre `reportes.py`; nueve aprobaciones en ocho PR. |
| César (Lab 2) | ChatGPT mediante Codex | Entender la etapa de parches, el prompt y el validador. | Pidió aclarar la redacción; añadió la referencia a su commit. | Revisó un archivo limpio y otro con error de sintaxis. |
| Kevin · etapa dictamen (2026-11-05) | Claude Code | Prompts, código y pruebas de dictamen. | Prompts, código y pruebas aceptados como los preparó el asistente; Kevin definió el alcance, configuró su llave y autorizó las ejecuciones. | 92 pruebas sin red; ejecuciones reales en `bitacora/dictamen/`; v1 válida 1/6 al primer intento → v2 6/6. |
| Kevin · documento técnico (2026-11-05) | Claude Code (Claude Opus 5.5) | Sección 11 e integración del dictamen en el documento del Avance 1. | Se conservaron los resultados A/B/C/D. | Contraste con `av1_resumen.json`; 92 pruebas en Actions. |
| Equipo · Avance 1 (2026-11-05/06) | ChatGPT mediante Codex | Corrección de evidencias, cambio a Gemini 3.1 y medición A/B/C/D. | Se separaron las 62 respuestas de Gemini 3.5; no se rebajaron metas. | 240/240 ejecuciones; exactitud A/B/C/D 0.60/0.70/0.75/0.95; D falló el p95. |
| Luis (Avance 2) | ChatGPT | Pantalla de selección y autorización de Ruff. | Separar la selección de la autorización; el permiso no se reutiliza. | `importacion.py` ejecutada; `variable.py` rechazada. |
| Alan (A3 + A4) | Claude (Anthropic) | Auth, endpoint, agente, validador y pruebas. | Aceptó PBKDF2 y el token HMAC; añadió hash falso, intentos en SQLite y límite 30/min; rechazó una biblioteca externa, MFA y 25 pruebas generadas. | 155 pruebas aprobadas y 4 omitidas; A4 0/5 → 5/5. |
| Alan · calibración (2026-11-29) | ChatGPT mediante Codex | Hojas de calificación y comparación. | Notas propuestas con asistencia y revisadas; se conservó la procedencia. | κ humano 0.832; juez 0.664 / 0.839. |
| Equipo · defensa del Avance 2 | Codex | Issues #39, #40 y #41. | Corrección del enmascaramiento y de las trazas; pruebas con datos ficticios. | 159 pruebas; 115 respuestas con 8/8 metas; PR #47. |
