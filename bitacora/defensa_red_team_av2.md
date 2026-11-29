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
- **GitHub Actions.** El paso de pruebas pasó. La comprobación del contrato falló porque las 115 respuestas guardadas pertenecen al motor anterior. El flujo requiere generar una medición con la versión corregida. [Resultado de GitHub Actions](https://github.com/alanrivera066/Project_v2_TSTI/actions/runs/46323806182)
- **Cierre de los issues.** La verificación aquí documentada usó ejemplos propios y datos ficticios. Falta completar la medición formal, dejar la evidencia de validación que pide el curso en cada issue y revisar los falsos positivos antes de integrar el PR.
