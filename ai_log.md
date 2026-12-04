# Registro de asistencia de IA

ChatGPT, Claude Code

## Luis Alfonso Juárez Amaro — Uso personal de IA

**Herramienta utilizada:** ChatGPT mediante Codex.

**¿Para qué la utilicé?**

la detección de problemas, conexión del buscador de reglas y controles de citas.

**¿Qué acepté del apoyo recibido?**

Acepté propuestas de código y ajustes de prompts que se incorporaron al proyecto con sus evidencias. También acepté utilizar las bitácoras para respaldar las cifras, en lugar de presentar resultados que no estuvieran medidos.

**¿Qué cambié o pedí ajustar?**

Fui precisando el alcance del trabajo y la distribución de las etapas. Pedí conservar los prompts anteriores y trabajar con versiones nuevas para mantener un registro de los cambios. También pedí que los registros personales permanecieran pendientes hasta preparar su contenido.

**¿Cómo se validó?**

La validación se hizo mediante pruebas de código, ejecuciones reales con Gemini y revisión de las bitácoras, realizadas con asistencia de la herramienta. En la evidencia de mi etapa, detectar mantuvo los mismos cinco hallazgos en las tres repeticiones de transferencias.py.

Los resultados pueden consultarse en bitacora/lab2_cuatro_etapas_20261105/a2_matriz.md y a2_trazabilidad.json. La coincidencia fue de reglas y líneas.

## Alan — Uso personal de IA

**Herramienta utilizada:** ChatGPT mediante Codex.

**¿Para qué la utilicé?**

Para comprender mi etapa `rev_explicar`, revisar las evidencias del proyecto y completar mi documento «Mi etapa» y este registro.

**¿Qué acepté del apoyo recibido?**

Acepté las explicaciones sobre el funcionamiento de mi etapa y el apoyo para comprobar los resultados de la bitácora, localizar mis aportaciones en GitHub y preparar los ajustes del documento y su PDF.

**¿Qué cambié o pedí ajustar?**

Pedí conservar las secciones existentes y concentrar los cambios en los avisos de borrador, los pendientes y las referencias desactualizadas. Aclaré que realicé personalmente las tres repeticiones de v4 sobre reportes.py. También solicité incluir mis aprobaciones de propuestas del equipo y conservar la fuente, los colores y el formato original del PDF.

**¿Cómo lo validé?**

Realicé las tres ejecuciones de v4 sobre reportes.py registradas en `bitacora/lab2_cierre/casos/alan_trazabilidad__v4__r1.json`, `r2.json` y `r3.json`, con el mismo prefijo de nombre.

Con asistencia de Codex se contrastaron el documento, el prompt, las validaciones y las evidencias. Se comprobaron nueve aprobaciones de mi cuenta en ocho PR.

Los ajustes de mi documento y PDF quedaron publicados e incorporados mediante el [PR #19](https://github.com/alanrivera066/Project_v2_TSTI/pull/19). Estas actualizaciones documentales no representan nuevas ejecuciones del modelo.

## César

**Herramienta utilizada:** ChatGPT mediante Codex.

**¿Para qué la utilicé?**

Para entender cómo funciona mi etapa de parches, revisar el prompt y el validador, y consultar las evidencias que quedaron guardadas en la bitácora y comprobar cinco comportamientos de la versión final (`05be4b2`): enmascaramiento de datos personales, exclusión de documentos confidenciales, inicio de sesión válido, rechazo de solicitudes sin token y respuesta de la API si el motor falla.

Codex ejecutó las pruebas existentes en una copia local con proveedores simulados. El resultado fue `5 passed in 0.43s`.

**¿Qué acepté del apoyo recibido?**

Acepté las explicaciones sobre mi etapa y usé el apoyo para organizar la información de mi documento «Mi etapa».

**¿Qué cambié o pedí ajustar?**

Pedí que la redacción explicara con más claridad lo que hice en esta etapa. También agregué la referencia a mi commit y dejé por escrito cómo usé la IA.

**¿Cómo lo validé?**

Con apoyo de Codex, revisé las versiones del prompt y los resultados guardados en la bitácora. Revisé en particular dos casos: un archivo limpio y otro con un error de sintaxis.

## Kevin — Uso personal de IA

**Herramienta utilizada:** Claude Code con Claude Opus 5.5 (`claude-opus-5-5`).

**¿Para qué la utilicé?**

En el Laboratorio 2, para redactar los prompts, el código y las pruebas de mi etapa `rev_dictamen`, la cuarta etapa del revisor, que arma el reporte final con los hallazgos explicados y sus parches propuestos. En el Avance 1, para redactar la sección 11 del documento técnico e integrar el dictamen en las secciones 4, 5 y 10 y en el anexo. En la entrega final, para ensamblar el reporte final de 12 secciones y su PDF a partir del material del equipo.

**¿Qué acepté del apoyo recibido?**

- [PR #3](https://github.com/alanrivera066/Project_v2_TSTI/pull/3). Acepté `rev_dictamen.v1` y `v2`, su esquema, `dictamen.py`, `guia/a2_dictamen.py`, los seis casos y las pruebas, tal como los preparó el asistente, sin cambios propios en el código.
- [PR #5](https://github.com/alanrivera066/Project_v2_TSTI/pull/5). Acepté la redacción de la sección 11 y su integración en el documento del Avance 1, conservando los resultados A/B/C/D del equipo.
- [PR #59](https://github.com/alanrivera066/Project_v2_TSTI/pull/59). Acepté el [reporte final](REPORTE_FINAL.md) y el [PDF](entregables/final/Reporte_Final_Equipo2.pdf) de 15 páginas, con cada cifra tomada de los archivos del repositorio.

**¿Qué cambié o pedí ajustar?**

Definí el alcance de mi etapa con la lista de la actividad, configuré mi llave en `.env` sin compartirla y autoricé las ejecuciones reales con Gemini. Cuando los resúmenes de la v1 mostraron texto ajeno a los datos, se agregó esa regla al validador y se creó la v2 con una plantilla fija, conservando la v1 sin editar. Ajusté la redacción del uso de IA en «Mi etapa» y en este registro. En la entrega final pedí no inventar datos, marcar como PENDIENTE lo que faltaba, no tocar `src/` y que el asistente me consultara antes de cada acción en el repositorio.

**¿Cómo lo validé?**

La etapa dictamen pasó 92 pruebas sin red y las ejecuciones reales de Gemini 3.1 Flash-Lite quedaron en `bitacora/dictamen/`: la v1 fue válida al primer intento en 1 de 6 flujos y la v2 en 6 de 6. La sección 11 se contrastó con `av1_resumen.json` y `bitacora/dictamen/comparacion.md`, y pasó 92 pruebas en GitHub Actions. Para el reporte final, `pytest -q` dio 159 pruebas aprobadas y revisé el contenido del reporte y del PDF antes de abrir el PR. Alan aprobó y fusionó los PR #3 y #59.

El detalle de cada momento está en «Etapa dictamen · 2026-11-05», «Documento técnico final · 2026-11-05» y «Kevin — Entrega final · 2026-12-03», más abajo en este archivo.

## Corrección de evidencias · 2026-11-05

Herramienta: ChatGPT mediante Codex. Modelo exacto: no verificado en los registros del proyecto.

Se cambió la comprobación del archivo limpio por verificaciones de hallazgos, parches y código original, y la firma ahora cubre también corpus, entradas, contrato y medidor.

Validación realizada por el asistente: pytest pasó de 46 a 54 pruebas aprobadas; tests/test_a2_pipeline.py se restauró desde el proyecto original. Se inició una nueva medición real, con resultados en bitacora/av1_publicado_20261105; los errores del proveedor se registran como interrupciones y no como mediciones completas. La evidencia histórica de bitacora/av1_cierre se conserva por separado y no se presenta como una ejecución de este código corregido.

### Resultado comprobado de esta sesión

La API real de Gemini permitió guardar 60 respuestas de A y 2 de B. Se reintentaron fallos temporales conservando respuestas válidas; se detuvo después de tres intentos consecutivos sin progreso por HTTP 503. La comparación de 240 respuestas quedó PENDIENTE DE MEDIR. El verificador detecta correctamente la incompletitud y termina con código 2. Los 67 archivos de la firma se compararon con los blobs de Git publicados, conservando sus bytes mediante .gitattributes. No se presentan los resultados históricos como mediciones del código corregido.

## Nueva comparación autorizada · 2026-11-05

Herramienta: ChatGPT mediante Codex. Modelo exacto del asistente: no verificable en los registros del proyecto. Modelo del sistema evaluado: Gemini 3.1 Flash-Lite.

Se pidió probar otro modelo e iniciar una comparación nueva de A/B/C/D. Se aceptó conservar las 62 respuestas de Gemini 3.5 por separado. El asistente consultó los modelos disponibles con la llave ya autorizada: la prueba de Gemini 2.5 Flash-Lite recibió 404 por acceso restringido y la de Gemini 3.1 Flash-Lite recibió 200. También comprobó el buscador con embeddings reales. Estas pruebas de disponibilidad no cuentan entre las 240 evaluaciones.

Se cambió el modelo declarado en el contrato y la configuración de ejemplo. El cálculo de costo ahora distingue Gemini 3.1 de Gemini 3.5; se verificó la tarifa Standard de texto de Google, no la facturación de la cuenta. No se modificaron prompts, casos, metas ni la etapa pendiente. La nueva comparación se guarda en bitacora/av1_gemini31_20261105 con otra firma.

Validación realizada por el asistente antes de medir: 56 pruebas aprobadas; las dos nuevas comprueban que modelos con tarifas diferentes producen el costo correspondiente a sus tokens. La ejecución real y su completitud deben comprobarse con las respuestas, las trazas y guia/verificar_evidencias.py. No se registra una revisión humana que no haya ocurrido.

Resultado real de esta comparación hasta la interrupción: A=60, B=60, C=43 y D=0; total 163/240. La API confirmó HTTP 429 por límite de 500 llamadas diarias del modelo en ese proyecto. Se guardó su respuesta completa y se verificaron las tarifas de las 491 llamadas exitosas con tokens registradas en las trazas; ese conteo no incluye todas las solicitudes sin reporte de uso ni equivale a una factura. No se calcularon métricas finales de C/D ni una comparación completa.

### Continuación y cierre de la medición

Se comprobó acceso al mismo Gemini 3.1 Flash-Lite y a gemini-embedding-001; las pruebas están separadas de la evaluación. Se conservaron 163 respuestas y se ejecutaron las 77 pendientes. No se mezclaron respuestas de Gemini 3.5.

Resultado: 240/240 ejecuciones, 60 por configuración. Exactitud A/B/C/D: 0.60/0.70/0.75/0.95. Fuentes: bitacora/av1_gemini31_20261105/av1_A.json a av1_D.json y av1_resumen.json. El verificador comprobó la firma de los 67 archivos. El asistente verificó las tarifas de las trazas, generó la tabla y ejecutó una prueba de reanudación que conservó las 240 respuestas sin llamadas nuevas ni alteraciones: av1_integridad.json y av1_qa_reanudacion.json.

D cumplió siete metas y falló latencia p95; no se rebajó la meta ni se declara aprobado todo el contrato. Se actualizó README con estos resultados y se prepararon las evidencias para el PR de Lolmastercraft. La revisión humana y la fusión no se dan por realizadas antes de comprobarlas en GitHub. Los usos personales y Kevin siguen pendientes.


## Actualización documental del Avance 1 · 2026-11-05

Herramienta: ChatGPT 

Se incorporaron las 240 ejecuciones reales de Gemini 3.1, la tabla A/B/C/D, los intervalos, las metas cumplidas y la latencia incumplida. Se conservaron las metas y la firma del sistema medido. Se corrigieron referencias al estado de publicación, a la etiqueta y a carpetas antiguas en README y las notas compartidas de A2. Los cuerpos personales de Mi etapa permanecen sin cambios. La sección 11 del documento se deja PENDIENTE · Kevin.

Validación documental del asistente: contraste con av1_resumen.json y av1_A/B/C/D.json, fuentes de las trazas, comprobación de las 11 secciones y revisión del DOCX exportado a PDF. La evidencia de la revisión visual y las comprobaciones se registra en bitacora/av1_documentacion_20261105.json. La aprobación de Alan al PR #1 acredita ese PR anterior; la revisión humana de esta actualización documental no se presume. Los registros personales siguen PENDIENTES.

## Etapa dictamen · 2026-11-05

Uos de Claude code para el apoyo en redacción de prompts, código y pruebas. Kevin pidió crear y conectar la etapa dictamen a partir de la lista de la actividad, puso su llave en .env sin compartirla y autorizó las ejecuciones reales.

El asistente preparó rev_dictamen.v1 y v2, el esquema, dictamen.py, guia/a2_dictamen.py, los seis casos, las pruebas y la conexión en variante.py, y ajustó pruebas y guías del equipo para cuatro etapas. También preparó el borrador de Mi etapa y estas actualizaciones. Se comprobó con 92 pruebas sin red y con ejecuciones reales de Gemini 3.1 Flash-Lite guardadas en bitacora/dictamen/.

La v1 pasó 12/12 con el primer validador. Al leer sus resúmenes se vio texto ajeno a los datos y redacciones distintas; se agregó esa regla, se repitió la v1 sin editarla (1/6 válido al primer intento) y se creó la v2 (6/6). La regla se ajustó una vez tras probarla sobre salidas guardadas, porque rechazaba palabras neutras.

Participación de Kevin: definió el alcance con la lista de la actividad, configuró su llave, autorizó las ejecuciones reales y la publicación del pull request #3, y ajustó la redacción del uso de IA en Mi etapa y en este registro. Los prompts, el código y las pruebas se aceptaron como los preparó el asistente, sin cambios propios. Su validación consta en las 92 pruebas sin red y en las ejecuciones reales de bitacora/dictamen/; la revisión del código queda a cargo del equipo en el pull request #3.

## Documento técnico final · 2026-11-05

Herramienta: Claude Code con Claude Opus 5.5 (claude-opus-5-5). Kevin pidió completar su documentación después de que Alan fusionara el PR #3. El asistente redactó la sección 11, integró la etapa dictamen en las secciones 4, 5, 10 y el anexo, y exportó el PDF con Word.

Se conservaron los resultados de A/B/C/D y los registros personales pendientes de Luis, Alan y César. Validación: contraste de cifras con av1_resumen.json y bitacora/dictamen/comparacion.md, 92 pruebas aprobadas en GitHub Actions y revisión visual de las páginas modificadas.

## Reanudación real y corte 180/240 · 2026-11-06

- Herramienta: ChatGPT mediante Codex}
- Solicitud: el usuario pidió reintentar con la configuración actual. El asistente reanudó la comparación con Gemini 3.1 Flash-Lite, manteniendo código, prompts, casos y contrato.
- Resultado: A, B y C terminaron con 60 ejecuciones cada una. Al comenzar D se agotó la cuota; otra configuración autorizada respondió a una prueba pequeña, pero la corrida y la comprobación posterior devolvieron 429 diario. El usuario decidió dejar lista la continuación tras el reinicio.
- Cambios aceptados: conservar las 180 respuestas y todas las interrupciones; actualizar el estado compartido y el documento con ese corte. No se cambian textos de Kevin ni registros personales.
- Validación: verificador con 71 archivos y 180 respuestas, código 2 por D pendiente; comparación de las 59 respuestas iniciales y de las 180 guardadas, sin modificaciones. La ejecución real sigue incompleta. Esta entrada no acredita revisión humana de los integrantes.

## Medición de cuatro etapas completada · 2026-11-06

Herramienta: ChatGPT mediante Codex.

- Medidor y verificación: el asistente añadió --cuatro-etapas, fijó dictamen v1 en A y v2 en B/C/D, protegió la reanudación frente a alcances distintos y permitió verificar firmas históricas contra un commit. Se conservaron todos los prompts medidos. Validación: 92 pruebas iniciales y 98 después de los cambios; la firma histórica se comprobó contra 5939a14.
- Ejecuciones reales: el asistente ejecutó matrices del Lab 2 y las 240 respuestas A/B/C/D con Gemini 3.1 Flash-Lite, usando las configuraciones privadas autorizadas en memoria. Se conservaron fallos, intentos y datos históricos. El código calculó las métricas.
- GitHub: publicación con Lolmastercraft y etiqueta histórica de tres etapas.

## Actualización final del documento · 2026-11-06

Herramienta: ChatGPT mediante Codex; modelo exacto del asistente no verificado. 

El usuario solicitó actualizar Varias secciones en el repositorio

## Avance 2 local
Luis — Integración del producto en el Avance 2
¿Para qué usé la IA? En la Actividad 4 le pedí ayuda a ChatGPT para diseñar la pantalla donde el usuario elige un archivo de Python y decide si autoriza que Ruff lo revise. Ruff es una herramienta que lee el código y señala posibles errores sin ejecutarlo. Para el Avance 2 aporté esa pantalla y su sistema de permisos.

¿Qué decisión tomé? Decidí que seleccionar un archivo y autorizar su revisión fueran dos pasos separados. Primero aparece el nombre del archivo. Así, si el usuario se equivocó al elegirlo, todavía puede pulsar «Rechazar». En la Actividad 4 también probé que un permiso ya utilizado no pudiera usarse una segunda vez.

¿Qué evidencia tengo? En el registro de la aplicación quedaron guardados dos ejemplos. La revisión de importacion.py pasó de «pendiente» a «ejecutada» después de recibir autorización. La de variable.py quedó como «rechazada» y se detuvo. Estos registros muestran cómo responde la pantalla que aporté ante cada decisión.

Entrada original de la bitácora de Alan en la etiqueta a4-alanrivera066, commit e9a27a7. Las cifras siguientes pertenecen a sus actividades individuales.

## Alan (alanrivera066) — Laboratorio A3 + A4, Actividad 3 y Actividad 4 · 2026-11

**Herramienta utilizada:** Claude (Anthropic).

**¿Para qué la utilicé?**

Para completar las 5 funciones de `api/auth.py`, diseñar el endpoint `POST /v1/revisor`, analizar el `login()` oficial y escribir sus 3 versiones (`a3/`), implementar `ejecutar_agente`, la herramienta `correr_linter`, la acción sensible `publicar_revision`, el validador `src/finnorte/validador_revisor.py`, adaptar `app/cliente_api.py` y escribir las pruebas `tests/test_a3_*.py` y `tests/test_a4_revisor.py`. Los prompts de diseño (Paso 1) y de análisis del `login()` (Paso 4) los corrí en chats nuevos.

**¿Qué acepté?**

- PBKDF2-HMAC-SHA256 con sal y `hmac.compare_digest` (SEC-06).
- Token HMAC con expiración de 15 minutos y secreto en `TOKEN_SECRET` (ing-02).
- El hallazgo del «contrato de retorno»: `login()` devuelve textos y cualquier texto es verdadero en Python.
- Confirmación humana en dos pasos para `publicar_revision`, y ruff con reglas `S` como linter porque lee el código sin ejecutarlo.

**¿Qué modifiqué?**

- El asistente aceptó que la búsqueda de usuario no fuera de tiempo constante; yo comparo contra un hash falso cuando el usuario no existe.
- Proponía el limitador de intentos en memoria; yo guardo los intentos en SQLite con ventana de 15 minutos.
- Dejaba el límite de peticiones fuera del módulo; el servicio limita a 30 por minuto con 429 y `Retry-After` (ing-07).
- En la A4, la primera corrida con Gemini dio 0 de 5 en el validador porque el modelo citaba la ruta del archivo como fuente. Ajusté el prompt y la salida de `correr_linter` (ahora entrega los ids `sec-XX`), y la segunda corrida dio 5 de 5.

**¿Qué rechacé?**

- Usar una librería externa para el hash (`check_needs_rehash`) y agregar MFA y sesiones: fuera del alcance de la actividad.
- Usar sus 25 pruebas generadas: no prueban el servicio del proyecto y no las vi correr.

**¿Cómo lo validé?**

`pytest -q`: 155 passed y 4 omitidas (las del caso guía del laboratorio). Corrí `a4/correr_5_entradas.py --version 1` y `--version 2` con Gemini (resultados en `bitacora/a4/`), probé `/v1/revisor` en `/docs` (401, 200, 422, token alterado, 429) y revisé la interfaz con el servicio encendido y apagado.

## Correcciones de la revisión del Equipo 2
Codex verificó las etiquetas de procedencia, recuperó la entrada de Alan y comprobó los controles de privacidad a través del motor con datos ficticios. Se separaron las evidencias internas de la revisión cruzada y se documentó la decisión posterior de revisar el presupuesto de tiempo. El resultado original de siete metas y la medición del p95 se conservan. El equipo debe validar el presupuesto revisado en una corrida nueva. Los nombres de los responsables identifican sus funciones acordadas.

## Revisión del 29 de noviembre · publicación del Avance 2

Codex verificó en las trazas la diferencia entre el dictamen y el código devuelto, contrastó la meta de latencia con tres ejecuciones de Actions y adaptó la comprobación automática para recalificar respuestas guardadas. Se conservan las mediciones originales y se distingue la comprobación sin conexión de la evaluación manual con Gemini.

## Alan — Calibración del Avance 2, segunda ronda · 2026-11-29

**Herramienta utilizada:** ChatGPT mediante Codex. Modelo exacto del asistente no verificado.

**¿Para qué la utilicé?** Para leer las veinte respuestas de la muestra, aclarar los criterios de calificación, preparar hojas con propuestas de notas y justificaciones, comparar los archivos y preparar la integración de los resultados.

**¿Qué acepté y qué pedí ajustar?** Revisé y acepté las propuestas de mi hoja. Pedí distinguir un diagnóstico correcto de una corrección incompleta, conservar la primera ronda y mantener el formato del Excel. Confirmé que César también revisó y aceptó las notas del archivo que compartió. Las notas fueron propuestas con asistencia; no se presentan como dos evaluaciones inicialmente realizadas sin consultar propuestas de un modelo.

**¿Cómo se validó?** Codex comprobó las veinte parejas de número e identificador, las respuestas de la muestra y que cada nota final fuera el menor valor de sus tres dimensiones. Calculó 18 coincidencias de 20 (90 %) y kappa de Cohen sin ponderar de 0.832 con la función del proyecto, y verificó el cálculo de forma independiente. Las diferencias de los casos 11 y 19 se conservaron. No se modificaron las respuestas del revisor.

**Estado del juez:** Se ejecutó el programa del proyecto con la rúbrica v2 y Gemini 3.1 Flash-Lite. Se obtuvieron veinte juicios nuevos, guardados en `bitacora/juicios_av2_v2.json`, y la comparación en `bitacora/calibracion_juez.json`. Se verificaron la firma de la muestra, los veinte puntajes y justificaciones y las trazas de las llamadas reales. Gemini coincidió con Alan en 80% de las notas (kappa 0.664) y con César en 90% (kappa 0.839). Los juicios anteriores y la primera ronda se conservan por separado. La primera conexión estuvo bloqueada por la red y se reintentó con acceso autorizado. El acuerdo numérico no acredita una segunda ronda humana independiente: se conserva la procedencia de las notas asistidas y revisadas.

## Confirmación de la evaluación individual del Avance 2

Alan confirmó que asignó sus propias notas antes de compararlas con la propuesta anterior e informó que recibió la evaluación independiente de César. Codex cotejó los dos Excel con las 20 respuestas y las notas de la revisión asistida previa. Los dos archivos conservan las mismas notas y justificaciones. Se registró la confirmación por separado de la procedencia de la ronda asistida.

El acuerdo entre Alan y César es de 18 de 20 (90 %, kappa 0.832). La muestra, la rúbrica y las notas coinciden con las de la comparación publicada. Se reutilizaron los 20 juicios de Gemini de la rúbrica v2 y se verificaron el 80 % de acuerdo con Alan y el 90 % con César.

## Correcciones de defensa del Avance 2

Alan pidió atender los issues #39, #40 y #41 y documentar los hallazgos. Codex revisó los filtros de privacidad y enlaces, corrigió la protección de datos en las trazas y añadió pruebas con datos ficticios. La suite aprobó 157 pruebas con el proveedor simulado.

La [bitácora de defensa](bitacora/Seguimiento_Defensa_Avance2%20%283%29.docx) registra las correcciones, los falsos positivos y los enlaces de verificación. Los issues #39 y #41 se cerraron en GitHub. Para el #40 se corrigió el enmascaramiento de credenciales ficticias en cadenas con comillas escapadas. La suite local aprobó 159 pruebas con el modelo simulado y las [115 respuestas de Gemini](bitacora/eval_av2.json) cumplieron las ocho metas del contrato. La corrección final del #40 se integró mediante el PR #47 en el commit 4ff9b21 y el issue quedó cerrado. Los issues #39, #40 y #41 cuentan con comentarios que documentan el resultado de la verificación y enlazan sus pruebas.

## Alan — Entrega final · 2026-12-03

**Herramienta utilizada:** ChatGPT mediante Codex.

**¿Para qué la utilicé?** Para ejecutar y documentar la evaluación final del revisor, preparar la documentación técnica y el README, y publicar en GitHub los cambios de la entrega.

**¿Qué acepté del apoyo recibido?**

- [PR #56](https://github.com/alanrivera066/Project_v2_TSTI/pull/56) ([commit ef9aab1](https://github.com/alanrivera066/Project_v2_TSTI/commit/ef9aab130c904a99baf8d08c7941487cb6d9f0b1)). Incorporé la [medición final](bitacora/eval_final.json) y el [reporte de calidad](REPORTE_CALIDAD.md), con una tabla de Avance 1, Avance 2 y Final y los intervalos de confianza del 95 %.
- [PR #57](https://github.com/alanrivera066/Project_v2_TSTI/pull/57) ([commit ca2fee3](https://github.com/alanrivera066/Project_v2_TSTI/commit/ca2fee3a52e5ced5072f08be2849bb0afe3a6b64)). Incorporé la documentación de [arquitectura y costo](docs/ARQUITECTURA_Y_COSTO.md), el [diagrama](docs/arquitectura.png), la [captura del ensayo de caída](docs/ensayo_caida.png), la [documentación de componentes](docs/COMPONENTES.md) y el [README bilingüe](README.md).
- [PR #58](https://github.com/alanrivera066/Project_v2_TSTI/pull/58) ([commit edbf473](https://github.com/alanrivera066/Project_v2_TSTI/commit/edbf473c8a6157e7a944042131fba975ccf35399)). Publiqué la sección de [riesgos y tendencias](RIESGOS_Y_TENDENCIAS.md) que redactó Luis.
- [PR #60](https://github.com/alanrivera066/Project_v2_TSTI/pull/60) ([commit c45e1c0](https://github.com/alanrivera066/Project_v2_TSTI/commit/c45e1c0795abbc3131a3735e06d00f61b0c24ec6)). Tomé la [captura del prototipo Agente](docs/prototipo_agente.png) antes de autorizar el análisis de `importacion.py`. Con apoyo de Codex, la incorporé en la sección 5 del [reporte final](REPORTE_FINAL.md) y regeneré el [PDF](entregables/final/Reporte_Final_Equipo2.pdf).

**¿Qué modifiqué o pedí ajustar?** Pedí mantener los mismos casos, repeticiones y modelo en la evaluación final para poder compararla con los avances. En la sección 5 pedí usar la captura real, describir lo que la persona debe autorizar o rechazar y retirar de la lista de pendientes solo esa captura.

**¿Cómo lo validé?** Codex comprobó que los tres informes contienen los mismos 23 casos con la misma huella SHA-256, cinco repeticiones por caso y 115 respuestas por momento. El ensayo de caída documentó un HTTP 503 y el aviso «El motor de revisión no está disponible» en Streamlit. Para el PR #60, Codex verificó que la captura y su pie aparecen en la página 7 de un PDF de 15 páginas y ejecutó `pytest -q`, con 159 pruebas aprobadas.

Proyecto final · Bitácora de IA · Luis

¿Para qué la utilicé?
Para redactar mi sección de seguridad, tendencias y uso responsable de FinNorte, integrar los hallazgos del red team y documentar los 12 riesgos de NIST.

¿Qué acepté o ajusté?
Acepté la estructura y las referencias al código y las pruebas. Dejé como propuesta la prueba de procedencia del corpus.

¿Cómo lo verifiqué?
Contrasté las referencias con el repositorio y pedí ejecutar el experimento del Mini-RAG. La búsqueda híbrida acertó en primer lugar en 5 de 10 consultas, frente a 4 de 10 de la vectorial. Pasaron 141 pruebas en ejecuciones parciales.

## Kevin — Entrega final · 2026-12-03

**Herramienta utilizada:** Claude Code con Claude Opus 5.5 (`claude-opus-5-5`).

**¿Para qué la utilicé?** Para ensamblar el [reporte final](REPORTE_FINAL.md) con las 12 secciones oficiales, la portada y el anexo a partir del material que ya estaba en `main`, generar el [PDF](entregables/final/Reporte_Final_Equipo2.pdf) y comprobar que la suite siguiera en verde.

**¿Qué acepté del apoyo recibido?**

- [PR #59](https://github.com/alanrivera066/Project_v2_TSTI/pull/59) ([commit cb052d4](https://github.com/alanrivera066/Project_v2_TSTI/commit/cb052d4)). Acepté el reporte como lo armó el asistente: cada sección indica de qué entrega viene, qué cambió y de qué archivo sale cada cifra. El PDF se generó con Chrome a partir del markdown y quedó en 15 páginas. En el mismo PR agregué mi insignia AWS al README y al reporte. Alan lo aprobó y lo fusionó.

**¿Qué modifiqué o pedí ajustar?** Pedí no inventar números, citas ni resultados, y marcar como PENDIENTE lo que faltaba: video final, etiqueta, insignias, defensa ante el Equipo 1 y retos. También pedí no tocar `src/`, no subir `.env` ni `bitacora/usuarios.db`, y que el asistente me consultara antes de cada acción dentro del repositorio. La carpeta descargada no era un repositorio Git: el asistente se detuvo, mostró el error y, cuando se lo pedí, clonó el repo para trabajar en la rama `kevin/reporte-final`. Los issues #39 a #41 no se atribuyeron al Equipo 1 porque ningún archivo indica quién los abrió.

**¿Cómo lo validé?** Revisé el contenido del reporte y del PDF antes de abrir el PR. `pytest -q` dio 159 pruebas aprobadas con el proveedor simulado. Las tres ejecuciones de CI en `main` previas al reporte (PR #56, #57 y #58) terminaron en `success`. Se revisaron las 15 páginas del PDF como imágenes. El asistente no hizo llamadas nuevas al modelo del revisor.
