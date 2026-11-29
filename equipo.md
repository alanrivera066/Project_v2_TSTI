# Equipo 2 y fusión del Avance 2

Variante v2-revisor. Los responsables que siguen corresponden al acuerdo del equipo. La integración y las pruebas de esta copia fueron preparadas con Codex.

| Persona | Responsabilidad acordada | Qué revisar y explicar |
|---|---|---|
| Luis | Integración del producto y operación de la demo | Conexión de la interfaz con la API, confirmación, rechazo y evidencia visible |
| Alan | Evaluación, calibración y configuración de las comprobaciones automáticas | Mismos casos para ambos motores, resultados, acuerdo de los calificadores y reglas del flujo automático |
| César | Protección de datos y defensa | Filtro documental, saneo, pruebas, registros de antes y después y seguimiento del intercambio de seguridad |
| Kevin | Verificar main en verde cuando se publique, coordinar la etiqueta avance2, PDF y video, y narrar la demo | Contrastar el video con el reporte y dar voz a la demostración |

## Decisión de fusión

Las referencias a3-alanrivera066 y a4-alanrivera066 coinciden en e9a27a7. Se tomó de ellas el control validar_hallazgos que verifica reglas, líneas y fuentes. La API, la interfaz y la confirmación proceden de la A4 local de Luis. Su herramienta limita el análisis a un catálogo, liga el permiso al contenido y permite demostrar un rechazo. Se eligió un solo servicio y una sola pantalla para evitar dos sesiones de usuario. El adaptador llama al motor del equipo en src/finnorte; la etiqueta histórica permanece disponible para la comparación.

## Fuentes verificables de las actividades

| Pieza | Referencia y uso en el Equipo 2 |
|---|---|
| A3 de Luis | [a3-lolmastercraft](https://github.com/Lolmastercraft/Actividad-3-TSTDLI/tree/774df1ec8d39e86c7b1450981b99c1c722b21194). Autenticación que continuó en su A4. |
| A4 de Luis | [a4-lolmastercraft-r2](https://github.com/Lolmastercraft/Actividad-4/tree/7db4a9a9772601be3833b19ae7a0c8d63f10838c). Base de la pantalla, la API y Ruff. |
| A3 y A4 de Alan | [e9a27a7 en el repo del equipo](https://github.com/alanrivera066/Project_v2_TSTI/tree/e9a27a77b542eebd1e06bfac67f51c1c0032cf5e). Las dos etiquetas apuntan al mismo commit. Se incorporó validar_hallazgos y se recuperó la entrada original de su bitácora. |

Verificación de la interfaz de Luis: el archivo app/cliente_api.py de la entrega coincide con su versión publicada en 7db4a9a tras normalizar saltos de línea. SHA-256: a9deef03002e0c871fa837b8d93367550d5de57882ce1fefb9b23cfcdc312a69.
