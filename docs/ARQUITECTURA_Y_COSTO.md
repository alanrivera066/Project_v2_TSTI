# Arquitectura y costo de FinNorte

Equipo 2 · Entrega final · Variante `v2-revisor`

## 1. Diagrama de componentes

![Diagrama del revisor FinNorte. Streamlit llama a FastAPI. El motor consulta el corpus y Gemini, y verifica la salida. El agente espera permiso para usar Ruff. Los eventos se guardan en la bitácora y CI usa las respuestas guardadas.](arquitectura.png)

La aplicación tiene dos rutas. **Mi variante** revisa código Python con las reglas del corpus. **Agente** propone un análisis estático de un archivo del catálogo y espera la decisión de la persona. La integración continua corre fuera del servicio y recalifica la evidencia guardada. [API](../api/producto.py) · [Flujo de CI](../.github/workflows/ci.yml)

## 2. Secuencia de una solicitud

1. Streamlit envía el correo y la contraseña a `POST /auth/login`. FastAPI comprueba la cuenta en SQLite y devuelve un token firmado con HMAC y una vigencia máxima de 15 minutos. La interfaz guarda el token en la sesión y lo adjunta como `Authorization: Bearer <token>` a las llamadas protegidas.
2. En **Mi variante**, la interfaz envía el código a `POST /v1/v2-revisor`. El servicio comprueba la firma y vigencia del token, cuenta la petición en el límite por usuario y valida el esquema y la sintaxis de Python. Si se eligió una muestra del catálogo, comprueba también que el contenido coincida.
3. El motor enmascara la entrada, recupera fragmentos autorizados y ejecuta **detectar → explicar → parche → dictamen** con Gemini. El servicio valida el resultado con código local y devuelve el dictamen para que la interfaz muestre regla, línea, fuente y estado de verificación. Un dictamen rechazado queda en abstención y el artefacto se vacía.
4. En **Agente**, `POST /v1/agente` recibe la tarea y el nombre del archivo. El modelo propone una acción, el servicio comprueba sus argumentos y guarda una solicitud pendiente ligada a la persona, la copia del archivo y su huella SHA-256. La interfaz presenta los datos antes de pedir permiso.
5. **Autorizar** o **Rechazar** envía un booleano a `POST /v1/agente/confirmar/{id}` con el token de la misma cuenta. El servicio consume el permiso una sola vez. Si se autoriza dentro de plazo, Ruff lee la copia original y un validador comprueba sus avisos. Si se rechaza o vence, el servicio cierra la solicitud. [Interfaz](../app/cliente_api.py) · [Autenticación](../api/auth.py) · [Confirmación](../src/finnorte/agente_servicio.py)

## 3. Flujo de datos

| Paso | Datos y tratamiento | Tipo de operación |
|---|---|---|
| Sesión y entrada | El token se valida en la API. El código se trata como texto y se analiza su sintaxis. La contraseña, el token y la llave del proveedor se usan en sus operaciones respectivas. | Reglas locales |
| Preparación de la revisión | `pii.enmascarar` sustituye la PII y los secretos reconocidos antes de armar el prompt. La consulta de recuperación se construye con nombres y señales del árbol de sintaxis, sin adjuntar comentarios ni literales. | Reglas locales |
| Corpus y recuperación | El índice admite documentos públicos e internos y excluye el documento confidencial antes de generar embeddings. La búsqueda vectorial ordena por similitud y el motor vuelve a filtrar la clasificación de los fragmentos recuperados. | Embeddings y selección por reglas |
| Revisión y agente | Gemini recibe código saneado y contexto autorizado para proponer hallazgos, explicaciones, parches y dictamen. En el agente recibe la tarea enmascarada y el esquema del catálogo para proponer una acción. | Generación |
| Verificación y entrega | Los esquemas y validadores locales comprueban citas, líneas, reglas y coherencia. El motor sanea la salida visible y Ruff analiza texto por entrada estándar tras la confirmación. | Reglas locales |
| Evidencia | `trazas.registrar` oculta datos detectados al escribir los eventos del motor. El servicio registra estados del agente y el veredicto local. CI prueba el código y comprueba el contrato con las salidas guardadas del Avance 2. | Registro y verificación |

[Motor](../src/finnorte/variante.py) · [Recuperación](../src/finnorte/retrieval.py) · [PII](../src/finnorte/pii.py) · [Trazas](../src/finnorte/trazas.py)

## 4. Plan B por etapa

| Etapa | Respuesta implementada |
|---|---|
| Recuperación | El motor filtra los fragmentos y solicita revisión humana cuando un hallazgo carece de una cita verificable. El índice usa caché de embeddings del corpus. El fallo del servicio de embeddings puede llegar al manejador genérico de la API. `EMB_PROVIDER=hash` es un modo local configurable y BM25 es una línea base disponible en el índice. El servicio actual usa la búsqueda vectorial y el cambio a otro método requiere configuración o intervención. |
| Detectar | Si el JSON o las reglas del hallazgo fallan, el `Pipeline` permite un reintento con los errores del validador. Si persisten, detiene la revisión y devuelve abstención para revisión humana. |
| Explicar | Aplica el mismo reintento de validación y se abstiene cuando las fuentes no respaldan todos los hallazgos. |
| Parche | Un artefacto que falla su esquema o validación de negocio recibe un reintento. Agotado el reintento, la revisión se detiene. Los parches generados se presentan como propuestas. |
| Dictamen y validación | Reintenta el JSON inválido y pide revisión humana si el resultado final no se puede comprobar. El servicio retira el artefacto del dictamen rechazado. |
| Proveedor de generación | La capa del proveedor reintenta algunos errores de red, disponibilidad y cuota. Un `LLMError` que sale del motor de revisión se traduce a HTTP `503`. Si falla la propuesta del agente, la solicitud termina sin acción pendiente. |
| Herramienta | Un archivo no disponible, un error de Ruff o un timeout producen `error_herramienta` y un veredicto local con el motivo. El rechazo y la expiración también cierran la solicitud. |

**Ensayo de caída del generador.** Uvicorn sirvió `api.producto:app` con `LLM_PROVIDER=gemini`, `LLM_MODEL=gemini-3.1-flash-lite` y `GEMINI_API_KEY=invalida`. Configuramos `EMB_PROVIDER=hash` para que la recuperación local dejara llegar la solicitud al generador. Usamos una cuenta ficticia y una base en memoria. Gemini respondió `HTTP 400 API_KEY_INVALID`, el servicio devolvió **HTTP 503** en `POST /v1/v2-revisor` y Streamlit mostró **«El motor de revisión no está disponible.»** El panel de dictamen quedó vacío. El ensayo aísla la generación y la caída simultánea de embeddings queda fuera de la comprobación.

![Captura del ensayo en Streamlit. El revisor muestra «El motor de revisión no está disponible» y no publica un dictamen.](ensayo_caida.png)

El servicio usa un proveedor por configuración. Groq y Ollama están disponibles como adaptadores configurables y requieren validación con los mismos casos antes de cambiar la versión medida. El modo `fake` sirve para pruebas locales. [Pipeline](../src/finnorte/pipeline.py) · [Adaptadores](../src/finnorte/llm.py) · [Traducción de errores](../api/motor.py)

## 5. Riesgos operativos por módulo

| Módulo | Riesgos y control actual |
|---|---|
| Interfaz | Sesión vencida o red interrumpida. Informa del error, limpia el token tras `401` y pide volver a iniciar sesión. |
| Servicio y autenticación | Saturación por usuario o indisponibilidad de SQLite. El servicio limita peticiones y separa la validación de sesión del análisis. |
| Motor | Una etapa puede perder dependencia o entregar una salida inválida. El flujo para y prioriza revisión humana cuando falla la validación. |
| Recuperación | El corpus puede estar desactualizado o la búsqueda puede omitir una regla aplicable. Se validan las citas contra el contexto disponible y se registra la búsqueda. |
| Proveedor de generación | Cuota agotada o mayor latencia. Se registran tiempos y costo estimado y se devuelve un error controlado al agotar la recuperación de la llamada. |
| Agente | Una autorización puede caducar o perderse al reiniciar. El permiso tiene vigencia, está ligado a la cuenta y se consume una sola vez. |
| Herramienta | El archivo puede estar ausente o Ruff puede agotar su tiempo. Se valida la salida y se registra el fallo sin entregar avisos parciales. |
| Validador | Un control demasiado estricto puede rechazar un resultado útil. Se conserva el motivo para revisión humana. |
| Bitácora | Puede crecer en disco o conservar texto que el detector no reconoce. Los registros del motor se sanean y las decisiones del agente guardan estados y referencias. |
| CI | Una evidencia guardada puede quedar desactualizada tras cambiar el motor. La recalificación compara la huella y requiere evidencia compatible. |

Estos riesgos describen el diseño del producto. El marco de seguridad y tendencias pertenece a la sección 3 de la entrega. [Guía del curso](https://github.com/CyberProf-tecmi/lsca2318-curso/blob/main/proyecto/entrega_final/MANUAL_ENTREGA_FINAL.md)

## 6. Costo y techo de escala

La evaluación final registró `costo_promedio_usd = 0.002283` para 115 solicitudes. Multiplicamos ese valor por el volumen mensual, suponiendo una mezcla de consultas parecida a la muestra. Es una estimación de generación en USD. Embeddings, infraestructura, almacenamiento e impuestos quedan fuera de la cifra. [Evaluación final](../bitacora/eval_final.json) · [Reporte de calidad](../REPORTE_CALIDAD.md)

| Escenario | Revisiones al mes | Costo mensual de generación |
|---|---:|---:|
| Piloto | 1 000 | US$2.28 |
| Equipo | 10 000 | US$22.83 |
| Escala | 100 000 | US$228.30 |

### Tarifas de referencia verificadas el 1 de diciembre de 2026

| Entrada en el código | USD por millón de tokens de entrada / salida | Revisión de la referencia |
|---|---|---|
| `PRECIOS_MODELO`, Gemini 3.1 Flash-Lite | 0.25 / 1.50 | Coincide con la tarifa Standard de texto de Google para el modelo medido. |
| `PRECIOS["gemini"]` y Gemini 3.5 Flash-Lite | 0.30 / 2.50 | Coincide con Gemini 3.5 Flash-Lite. Para 3.1, `precios_llm` da prioridad a la entrada específica de modelo. |
| `PRECIOS["groq"]`, Llama 3.3 70B Versatile por defecto | 0.59 / 0.79 | Es una referencia ilustrativa. El modelo está retirado de los niveles Free y Developer y la ficha vigente lo lista como Enterprise. Su tarifa aplicable requiere confirmación comercial. |
| `PRECIOS["ollama"]` y `PRECIOS["fake"]` | 0 / 0 | El cálculo no añade una tarifa por token para el modo local o simulado. Ejecutar Ollama localmente usa recursos de la máquina. |

[Configuración](../src/finnorte/config.py) · [Precios de Gemini](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite) · [Retiro del modelo en Groq](https://console.groq.com/docs/deprecations) · [Ficha de Groq](https://console.groq.com/docs/model/llama-3.3-70b-versatile) · [Ollama](https://docs.ollama.com/quickstart)

### Solicitudes por minuto

- **API.** `API_LIMITE` admite 30 llamadas protegidas por minuto por usuario y proceso por defecto. Consultar el catálogo y confirmar acciones también consume esa cuota.
- **Proveedor.** Una revisión completa usa cuatro llamadas de generación sin reintentos. Si la cuota del proyecto es `R` RPM, el máximo teórico por generación es `⌊R / 4⌋` revisiones/min. Con el ritmo de evaluación de 4.5 s entre llamadas, el presupuesto de generación es de aproximadamente **3.3 revisiones/min** bajo ese supuesto. El valor de 4.5 s es del medidor, no de la API desplegada.
- **Capacidad operativa.** La cuota real del proyecto debe consultarse en AI Studio. Como ejemplo de dimensionamiento, con 60 RPM y cuatro llamadas por revisión el techo sería **15 revisiones/min**. También lo pueden reducir los reintentos, la cuota de tokens, la de embeddings y la latencia. Si hay picos, conviene limitar la concurrencia y aplicar espera progresiva ante `429`. [Límites de Gemini](https://aistudio.google.com/docs/rate-limits) · [Medidor](../herramientas/medir_version.py)

## 7. Matriz de decisión del proveedor

Los pesos se fijaron antes de asignar los puntajes. **Continuidad medida, 40 %**. **Costo con respaldo, 25 %**. **Facilidad de operación, 20 %**. **Control de dónde se procesa el dato, 15 %**. La escala va de 1 a 5. `5` indica evidencia directa o control completo en ese criterio, `3` indica soporte parcial y `1` indica evidencia insuficiente para esta entrega. Los resultados de alternativas son valoraciones de diseño.

| Opción | Continuidad 40 % | Costo 25 % | Operación 20 % | Datos 15 % | Total / 5 | Base de la puntuación |
|---|---:|---:|---:|---:|---:|---|
| Gemini 3.1 Flash-Lite | 5 | 5 | 5 | 3 | **4.70** | 115 respuestas finales, ocho metas y despliegue actual. El modelo se consume por API. |
| Gemini 3.5 Flash-Lite | 1 | 3 | 3 | 3 | 2.20 | Puede configurarse con el adaptador existente. Tiene tarifa publicada y queda por medir con la configuración final. |
| Groq con el modelo por defecto | 1 | 1 | 2 | 3 | 1.50 | El modelo actual requiere nivel Enterprise. Haría falta verificar acceso o elegir otro modelo y medirlo. |
| Ollama local | 1 | 3 | 2 | 5 | 2.30 | Procesa en la máquina que se configure. El costo total y el rendimiento dependen de su hardware. Falta medirlo con los 23 casos. |

Gemini 3.1 Flash-Lite se mantiene para esta entrega porque sostiene la comparación de los tres momentos y cumple el contrato. Un cambio de proveedor o de modelo requiere una nueva verificación con los mismos casos. [Continuidad y contrato](../REPORTE_CALIDAD.md)
