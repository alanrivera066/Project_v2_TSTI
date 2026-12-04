# Equipo 2 · Entrega final de FinNorte

**Materia:** LSCA2318 · **Variante:** `v2-revisor`

| Integrante | Aportación al proyecto | Evidencia |
|---|---|---|
| Luis Alfonso Juárez Amaro | Detección de problemas en Python e integración de la interfaz con la API. Documentó los riesgos y las tendencias, y ejecutó la evaluación del juez sobre las respuestas finales. | [Seguridad y tendencias](RIESGOS_Y_TENDENCIAS.md) · [Resultados del juez](bitacora/revision_juez_final.json) |
| Alan Mauricio Rivera Garza | Explicación de hallazgos con fuentes, validación, arquitectura y comparación de calidad entre los tres avances. Documentó el costo y el ensayo de caída. | [Calidad](REPORTE_CALIDAD.md) · [Arquitectura y costo](docs/ARQUITECTURA_Y_COSTO.md) |
| César Eduardo Valdez Pinto | Propuestas de parche y controles de protección de datos. Comprobó el enmascaramiento, la exclusión de documentos confidenciales, la autenticación y la respuesta ante una falla del motor. | [Bitácora de IA](ai_log.md) · [Pruebas de seguridad](tests/test_av2_seguridad.py) |
| Kevin Adrian Morales Palomo | Etapa de dictamen y coordinación del reporte, el video y la narración de la demo. | [Informe final](entregables/final/Reporte_Final_Equipo2.pdf) · [Presentación del equipo](https://drive.google.com/file/d/1__aEcyNNqhQ8NwSBOi2fLELVlHLc0EM4/view?usp=sharing) |

## Integración técnica del Avance 2

Las referencias a3-alanrivera066 y a4-alanrivera066 coinciden en e9a27a7. Se tomó de ellas el control validar_hallazgos que verifica reglas, líneas y fuentes. La API, la interfaz y la confirmación proceden de la A4 local de Luis. Su herramienta limita el análisis a un catálogo, liga el permiso al contenido y permite demostrar un rechazo. Se eligió un solo servicio y una sola pantalla para evitar dos sesiones de usuario. El adaptador llama al motor del equipo en src/finnorte; la etiqueta histórica permanece disponible para la comparación.

## Fuentes verificables de las actividades

| Pieza | Referencia y uso en el Equipo 2 |
|---|---|
| A3 de Luis | [a3-lolmastercraft](https://github.com/Lolmastercraft/Actividad-3-TSTDLI/tree/774df1ec8d39e86c7b1450981b99c1c722b21194). Autenticación que continuó en su A4. |
| A4 de Luis | [a4-lolmastercraft-r2](https://github.com/Lolmastercraft/Actividad-4/tree/7db4a9a9772601be3833b19ae7a0c8d63f10838c). Base de la pantalla, la API y Ruff. |
| A3 y A4 de Alan | [e9a27a7 en el repo del equipo](https://github.com/alanrivera066/Project_v2_TSTI/tree/e9a27a77b542eebd1e06bfac67f51c1c0032cf5e). Las dos etiquetas apuntan al mismo commit. Se incorporó validar_hallazgos y se recuperó la entrada original de su bitácora. |

Verificación de la interfaz de Luis: el archivo app/cliente_api.py de la entrega coincide con su versión publicada en 7db4a9a tras normalizar saltos de línea. SHA-256: a9deef03002e0c871fa837b8d93367550d5de57882ce1fefb9b23cfcdc312a69.
