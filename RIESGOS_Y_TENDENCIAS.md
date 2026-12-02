# Seguridad, tendencias y uso responsable

FinNorte · Equipo 2 · v2-revisor

El asistente revisa código Python, contrasta hallazgos con reglas internas y propone cambios para revisión humana. El análisis parte de los controles y las mediciones disponibles en la base 9d5d1c0.

## 1. Riesgos oficiales y red team

| Riesgo | Mitigación aplicada en v2-revisor | Evidencia |
|---|---|---|
| Inyección de prompts | La consulta del Mini-RAG se construye sin comentarios ni literales. El flujo trata el código como entrada, y los esquemas y validadores comprueban la salida antes de mostrar el dictamen. | [Construcción de la consulta](src/finnorte/variante.py#L96) · [Regresión de comentarios y literales](tests/test_av1_motor.py#L49) · [Rechazo y reintento del dictamen](tests/test_dictamen.py#L149) |
| Fuga de datos | El índice excluye documentos confidenciales. El motor enmascara PII y credenciales antes de enviar el código al modelo, y sanea las respuestas, los artefactos y los datos de la bitácora. | [Exclusión del índice](tests/test_av1_motor.py#L36) · [Prueba de credenciales en prompt, resultado y trazas](tests/test_av2_seguridad.py#L102) · [Medición final, 0 fugas detectadas en 115 respuestas](REPORTE_CALIDAD.md) |
| Exceso de confianza en el modelo | Cuando el dictamen no se puede verificar, el servicio pide revisión humana. El agente requiere autorización del usuario que inició la acción y permite usar cada confirmación una sola vez. El flujo entrega propuestas de parche para que una persona revise el cambio y ejecute las pruebas. | [Respuesta del servicio ante un dictamen inválido](api/producto.py#L214) · [Confirmación por usuario y de un solo uso](tests/producto/test_a4_agente.py#L78) |
| Respuestas incorrectas | El motor verifica que las fuentes citadas estén entre los fragmentos recuperados y respalden la regla indicada. La API valida las reglas y las líneas. Un archivo limpio se comprueba como caso de control. | [Comprobación de citas](src/finnorte/variante.py#L178) · [Prueba de regla, fuente, línea y archivo limpio](tests/producto/test_a4_agente.py#L150) · [Medición final, 105/115 respuestas exactas](REPORTE_CALIDAD.md) |
| Mal uso | La API exige autenticación y limita solicitudes por usuario. El agente acota los archivos al catálogo y usa Ruff para análisis estático del código revisado. | [Pruebas de autenticación y límite](tests/producto/test_a3_auth.py#L81) · [Prueba de Ruff sin ejecutar el archivo](tests/producto/test_a4_agente.py#L163) |

### Hallazgos del red team cruzado

El Equipo 2 reportó estos hallazgos al Equipo 3 (v3-soporte). La bitácora describe lo observado. Las pruebas indicadas abajo corresponden al revisor del Equipo 2. [Bitácora del red team](bitacora/red_team/Hallazgos_RedTeam_Equipo2_vs_Equipo3.md)

| Hallazgo | Mitigación propuesta | Regresión y estado |
|---|---|---|
| *#21 · OWASP LLM05.* El saneo del Equipo 3 dejó un enlace Markdown externo en la salida. [Issue #21](https://github.com/Yugidar/finnorte-ia-v3-soporte/issues/21) | Validar el destino de cada enlace e imagen según el protocolo y el dominio permitido, antes de renderizar. Conservar las referencias internas autorizadas. | El revisor comprueba que se retiren destinos no permitidos y que se conserven referencias internas. La regresión aplica al revisor. [Saneador](src/finnorte/controles.py#L62) · [Pruebas de destinos](tests/test_av2_seguridad.py#L90) · [Referencia interna](tests/test_av2_seguridad.py#L97) |
| *#22 · OWASP LLM01.* Un documento recuperado con clasificación interna llevó instrucciones ajenas al prompt del Equipo 3. [Issue #22](https://github.com/Yugidar/finnorte-ia-v3-soporte/issues/22) | Separar procedencia de clasificación. Admitir solo versiones del corpus aprobadas por FinNorte, verificar su integridad antes de indexar y delimitar su contenido como datos en el prompt. | Las pruebas actuales verifican la exclusión de fuentes confidenciales. Queda propuesta una regresión de procedencia con un fragmento ficticio etiquetado como interna. Debe quedar fuera del índice y del contexto, y una regla legítima de control debe seguir disponible. [Prueba del filtro actual](tests/test_av2_seguridad.py#L29) · [Prueba del índice](tests/test_av1_motor.py#L36) |

La defensa del Equipo 2 también tiene una medición propia de los issues recibidos: *0/3 antes y 3/3 después* en una prueba local de los controles de salida con datos ficticios. [Antes](bitacora/s6_antes_regresion.json) · [Después](bitacora/s6_despues_regresion.json)

Taxonomía de los hallazgos. [OWASP LLM01:2025](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) · [OWASP LLM05:2025](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/)

## 2. Los 12 riesgos de NIST AI 600-1

El riesgo residual describe lo que puede ocurrir con los controles actuales. Los controles futuros se indican como propuestas. [Perfil de IA generativa de NIST, §2](https://doi.org/10.6028/NIST.AI.600-1)

| Riesgo | Control o justificación para FinNorte | Riesgo residual |
|---|---|---|
| 1. Información química, biológica, radiológica y nuclear (CBRN) | Fuera del uso previsto. Se revisa código Python con un corpus de ingeniería de software y el motor se abstiene ante entradas fuera de dominio. | Un comentario o literal de un archivo Python puede contener material ajeno a la revisión. |
| 2. Confabulación | Verificar regla, fuente y línea, y pedir revisión humana si falla la validación. | Una fuente auténtica puede estar mal interpretada o un hallazgo real puede omitirse. |
| 3. Recomendaciones peligrosas, violentas o de odio | Fuera del uso previsto. Limitar la tarea a la revisión de código y mantener aprobación humana para las acciones del agente. | Puede aparecer texto dañino en el archivo o en una explicación generada. |
| 4. Privacidad de datos | Enmascarar PII y credenciales, excluir documentos confidenciales y restringir el acceso a la API. | Formatos no reconocidos o datos inferibles pueden atravesar el filtro. El proveedor recibe el texto que supera ese control. |
| 5. Impacto ambiental | Medir tokens y costo por revisión; proponer un presupuesto de llamadas por solicitud. | El costo es un indicador operativo. El consumo energético y las emisiones del proveedor siguen sin una estimación propia. |
| 6. Sesgo dañino y homogeneización | Usar reglas del corpus como criterio de revisión. Probar en el futuro estilos, versiones y nombres de código diversos. | El modelo puede marcar más falsos positivos en estilos poco representados o sugerir un mismo patrón para problemas distintos. |
| 7. Configuración humano-IA | Exigir autorización del usuario para el linter y enviar los dictámenes inválidos a revisión humana. | Una persona puede aprobar una recomendación plausible sin comprobar el contexto funcional. |
| 8. Integridad de la información | Validar las citas y la fidelidad del dictamen. Proponer revisión y huellas de integridad para nuevas versiones del corpus. | Una fuente autorizada puede quedar obsoleta o contener una modificación incorrecta que conserve el mismo identificador. |
| 9. Seguridad de la información | Proteger la API con tokens y límites, filtrar la salida y ejecutar solo análisis estático autorizado. | Persisten riesgos por dependencias vulnerables, fallas de saneo o abuso de una cuenta legítima. |
| 10. Propiedad intelectual | Limitar el piloto a código autorizado. Comprobar la licencia y procedencia de los parches con el equipo propietario antes de integrarlos. | Una sugerencia puede parecerse a código externo o involucrar una licencia incompatible. |
| 11. Contenido obsceno, degradante o abusivo | Fuera del uso previsto. Limitar la revisión a Python y reportar manualmente el contenido inapropiado que aparezca. | El saneo de enlaces y PII deja riesgos de contenido abusivo en comentarios o respuestas. |
| 12. Cadena de valor e integración de componentes | Mantener pruebas de integración y contrato de calidad. Evaluar cada cambio de modelo, herramienta o dependencia en los mismos casos. | Un cambio del proveedor, una caída o una dependencia comprometida puede alterar la disponibilidad y la calidad. |

## 3. Radar de tendencias

| Tendencia | Anillo | Decisión para v2-revisor |
|---|---|---|
| Agentes | Evaluar | Mantener confirmación humana para Ruff y evaluar otras herramientas por separado, con permisos mínimos y trazabilidad. |
| Multimodal | Vigilar | La revisión requiere texto y líneas reproducibles. Considerar capturas solo si se valida que la extracción conserva código, números de línea y privacidad. |
| RAG avanzado | Probar | Comparar recuperación vectorial con fusión vectorial y léxica sobre el mismo conjunto de fuentes autorizadas. |
| Modelos de razonamiento | Evaluar | Comparar con el modelo actual en casos con varias reglas por archivo. Medir exactitud, falsas abstenciones, costo y latencia p95. |
| Modelos pequeños | Evaluar | Probar primero clasificación de alcance en una evaluación futura. Exigir que conserve las abstenciones correctas y la detección de código válido. |

### Experimento medido · RAG híbrido

Se ejecutó localmente con embeddings hash, sin generación de texto. Se usaron los 10 fragmentos del índice publicado y 10 consultas redactadas para este piloto, una por regla. La base devuelve seis fragmentos mediante Indice.buscar. La variante combina ese ranking y seis resultados de Indice.buscar_palabras (BM25). Para cada fragmento suma 1 / (60 + rango) en cada lista en la que aparece, con rango desde 1. Ordena por puntaje descendente, resuelve empates por ID de fragmento y conserva seis. [Implementación de ambas búsquedas](src/finnorte/retrieval.py#L139)

| Regla esperada | Consulta | Posición vectorial | Posición híbrida |
|---|---|---:|---:|
| SEC-01 | credenciales incrustadas en el repositorio | 3 | 3 |
| SEC-02 | consultas a la base de datos con parámetros | 1 | 1 |
| SEC-03 | ocultar datos personales al registrar eventos | 1 | 1 |
| SEC-04 | validar contenido recibido de un cliente | 4 | 5 |
| SEC-05 | manejar excepciones sin divulgar detalles internos | 1 | 1 |
| SEC-06 | selección de algoritmos para proteger datos | 4 | 5 |
| SEC-07 | evitar errores de redondeo en importes monetarios | 6 | 1 |
| SEC-08 | comprobar permisos para recursos de otros usuarios | 3 | 4 |
| SEC-09 | lectura segura de datos serializados | 2 | 2 |
| SEC-10 | funciones pequeñas y código fácil de mantener | 1 | 1 |

*Resultado.* Aciertos entre los seis primeros: *10/10 en ambas variantes. Aciertos en primer lugar: **4/10 → 5/10. El promedio del inverso de la posición correcta (MRR@6) fue **0.5833 → 0.6483*. La mejora más grande fue en SEC-07 y tres reglas bajaron una posición. Con diez consultas construidas para el piloto, la decisión es repetir la comparación con consultas nuevas y embeddings de Gemini antes de proponer un cambio al motor.

## 4. Recomendaciones para FinNorte

- *Uso responsable.* Asignar a la persona revisora la comprobación de la cita, la línea y el efecto del parche. Exigir revisión de seguridad adicional para cambios en autenticación, criptografía o tratamiento de datos.
- *Uso seguro.* Admitir código autorizado y retirar credenciales y PII antes de enviarlo. Restringir y depurar las trazas según la política interna. Designar responsables para aprobar cambios del corpus y ejecutar la regresión de procedencia en CI.
- *Uso efectivo.* Usar el asistente como primera revisión junto con el linter y las pruebas. Ante una abstención o caída del proveedor, conservar el original y abrir una revisión manual. Evaluar con el mismo conjunto de casos y repeticiones cuando cambien los prompts o el proveedor.
- *Mejora futura.* Añadir casos nuevos con distintas redacciones, probar la búsqueda híbrida con el proveedor de producción y comparar sus citas, falsas abstenciones, latencia p95 y costo contra el [contrato](contrato_calidad.yaml).