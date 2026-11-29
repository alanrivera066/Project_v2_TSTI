# Correcciones de defensa del Avance 2

| Issue | Corrección | Verificación local |
|---|---|---|
| #40 | El revisor oculta valores reconocidos como credenciales en la entrada, los resultados y las trazas. | Muestras ficticias en los filtros, el artefacto, las trazas y el flujo completo con modelo simulado. |
| #39 | El detector admite separadores adicionales en CLABE, tarjetas y teléfonos. | Regresiones con puntos, espacios y lada entre paréntesis. |
| #41 | El saneador revisa también enlaces sin esquema, retira destinos que no puede validar y conserva los dominios permitidos. | Pruebas con destinos de ejemplo, enlaces internos y código que usa división entera. |

La suite local con el proveedor simulado aprobó 157 pruebas. La comprobación interna del motor aprobó sus 10 casos de privacidad con datos ficticios.

El informe formal guardado corresponde al motor anterior. El comprobador de GitHub rechaza reutilizarlo con esta versión. Falta ejecutar una nueva medición formal y documentar en los issues la validación de cierre.
