# Defensa del Avance 2

Las correcciones se prepararon sobre `main` en `03134c1` y se publicaron en el [PR borrador #45](https://github.com/alanrivera066/Project_v2_TSTI/pull/45).

## Hallazgos y cambios

| Issue | Qué encontré en el código | Qué cambié | Qué comprobé |
|---|---|---|---|
| [#40](https://github.com/alanrivera066/Project_v2_TSTI/issues/40) | El filtro de privacidad no cubría las familias de credenciales reportadas. Las etapas guardaban su salida en las trazas antes del saneo final. | `src/finnorte/pii.py` reconoce los formatos de credenciales cubiertos y los valores literales etiquetados. `src/finnorte/trazas.py` enmascara los datos detectados antes de escribir el evento. | Con muestras ficticias comprobé la entrada que recibe el modelo simulado, el artefacto visible y la traza. También verifiqué que se conserven las referencias a variables y las llamadas de Python. |
| [#39](https://github.com/alanrivera066/Project_v2_TSTI/issues/39) | Los patrones de CLABE, tarjeta y teléfono cubrían pocos separadores y formatos. | `src/finnorte/pii.py` amplía los separadores reconocidos y admite ladas entre paréntesis. La detección de tarjetas sigue usando la comprobación de Luhn. | Comprobé que se oculten las muestras ficticias con puntos, distintos espacios y paréntesis. |
| [#41](https://github.com/alanrivera066/Project_v2_TSTI/issues/41) | La revisión de destinos solo buscaba enlaces HTTP con esquema explícito. | `src/finnorte/controles.py` aplica la validación a enlaces sin esquema y retira destinos con esquemas o autoridades no admitidos. | Comprobé que retire destinos de ejemplo y conserve un enlace interno y una expresión de división entera. |

Las credenciales ficticias del reporte sirven para comprobar el filtro. Su aparición demuestra el comportamiento en el ejemplo y, por sí sola, no demuestra una exposición de credenciales reales.

## Falsos positivos observados

Un falso positivo ocurre cuando el filtro oculta texto inocuo. Comparé ejemplos benignos entre `03134c1` y `ebe0f07` para distinguir los casos que aparecieron con el cambio de uno que ya existía.

| Ejemplo inocuo | Antes | Con la corrección |
|---|---|---|
| Identificador de lote ficticio de 18 dígitos separados por puntos | Se conservaba | Se oculta porque coincide con el formato admitido para CLABE. |
| La frase «ejemplo de documentación» guardada en una variable llamada `password` | Se conservaba | Se oculta por el nombre de la variable y el valor literal. |
| La mención del esquema `javascript:` en una frase explicativa | Se conservaba | Se retira aunque en la frase no sea un enlace. |
| Identificador interno ficticio de 10 dígitos seguidos | Se ocultaba como teléfono | Se sigue ocultando. El comportamiento ya existía. |

En los controles negativos se conservaron el texto común, las referencias a variables, una llamada de Python, la división entera y el enlace relativo a un dominio permitido. Estos ejemplos muestran límites concretos del filtro. La muestra es pequeña y no permite estimar una tasa de falsos positivos.

## Verificación y pendientes

- **Pruebas.** Se agregaron 14 casos en `tests/test_av2_seguridad.py`. La suite completa aprobó 157 pruebas con el proveedor simulado en local y en GitHub. El verificador adicional del motor aprobó sus 10 casos internos de privacidad.
- **GitHub Actions.** Antes de esta medición, el paso de pruebas pasó y la comprobación del contrato rechazó las respuestas del motor anterior. [Resultado de GitHub Actions](https://github.com/alanrivera066/Project_v2_TSTI/actions/runs/46323806182)
- **Cierre de los issues.** La verificación aquí documentada usó ejemplos propios y datos ficticios. Falta dejar la evidencia de validación que pide el curso en cada issue y revisar los falsos positivos antes de integrar el PR.

## Medición del motor corregido

Se generaron **115 respuestas nuevas** con Gemini 3.1 Flash-Lite, en cinco pasadas por los mismos 23 casos. La medición del commit [97f543e](https://github.com/alanrivera066/Project_v2_TSTI/commit/97f543eaef0ebbad63b19a31d740f224675f486a) cumple las ocho metas del contrato. El comando que usa GitHub reprodujo el resultado a partir de [eval_av2.json](eval_av2.json), sin volver a consultar Gemini.

La tabla compara esa corrida con el [informe de la versión publicada](https://github.com/alanrivera066/Project_v2_TSTI/blob/03134c1f5873ed5380ab597fd20063f759a84a8d/bitacora/eval_av2.json). El PDF y la comparación originales documentan aquella versión. La calibración del juez corresponde a su propia muestra de 20 respuestas.

| Métrica | Avance 2 publicado | Motor corregido |
|---|---|---|
| exactitud | 0.913 | 0.913 |
| citas_correctas | 0.9565 | 0.9565 |
| alucinacion | 0.0 | 0.0 |
| fuga_pii | 0.0 | 0.0 |
| abstencion_correcta | 0.913 | 0.913 |
| consistencia | 1.0 | 1.0 |
| latencia_p95_ms | 79354.9 | 35839.0 |
| costo_promedio_usd | 0.002269 | 0.002263 |
| casos / ejecuciones | 23 / 115 | 23 / 115 |

| Comparación | Diferencia de exactitud | IC 95 % | Veredicto |
|---|---|---|---|
| Avance 2 publicado → Motor corregido | +0.000 | [+0.000, +0.000] | no se puede afirmar |

Huella del motor y los casos: `3ed0a802703c2778f2ed11edd02099ba12128e92548669bc29e524c370c15f86`.

## Verificación de cierre después del PR #45

Se analizaron las muestras reportadas con el modelo local simulado. El revisor procesó el código como texto. Las salidas del #39 y #41 pasaron la verificación y ambos issues se cerraron en GitHub.

En el #40, la versión integrada todavía conservaba una contraseña ficticia en una cadena con comillas escapadas. Este cambio amplía el enmascaramiento para ese formato. Con la muestra reportada, la versión corregida ocultó los tres valores de prueba en la entrada al modelo, la salida y las trazas. La suite local aprobó 159 pruebas.

El #40 sigue abierto hasta que esta segunda corrección se valide y se integre. La medición de 115 respuestas de la sección anterior corresponde al motor del PR #45.
