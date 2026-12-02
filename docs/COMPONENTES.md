# Componentes asistidos por IA

Equipo 2 · Entrega final · Sección 4

Las decisiones de diseño asistido provienen de las entradas de Luis y Alan en la bitácora de IA. Los flujos y los nombres de pruebas corresponden a la implementación fusionada del equipo. [Bitácora de IA](../ai_log.md) · [Procedencia de las actividades](../equipo.md)

## Servicio de revisión

```text
Validar token Bearer y límite de la cuenta
Validar esquema, tamaño y sintaxis del código recibido
Si se seleccionó catálogo, comparar con su archivo autorizado
Llamar al motor de revisión con el texto Python
Pasar el dictamen por el validador local
Entregar resultado verificado o abstención, y registrar el estado
```

- **Diseño asistido.** Se aceptaron propuestas para la API y la pantalla de revisión. La integración conserva una sola entrada de servicio para la interfaz y el motor del equipo. Alan incorporó el límite de llamadas por usuario al servicio. Las 25 pruebas generadas para otro servicio quedaron fuera de la suite integrada porque no verificaban el producto del equipo.
- **Pruebas.** `test_codigo_invalido_y_campos_extra`, `test_endpoint_sin_token`, `test_limite_por_usuario` y `test_motor_indisponible_devuelve_error_publico` en [test_a3_auth.py](../tests/producto/test_a3_auth.py). [Código de la API](../api/producto.py)

## Autenticación

```text
Registro: verificar formato, generar sal y guardar PBKDF2 en SQLite
Ingreso: consultar ventana de fallos de la cuenta
Recalcular la huella y comparar en tiempo constante
Usar un hash de prueba si la cuenta no existe
Si la cuenta es válida, emitir token firmado y con caducidad
En cada llamada, verificar firma, estructura y vigencia del token
```

- **Diseño asistido.** Alan aceptó PBKDF2-HMAC-SHA256, `compare_digest` y el token HMAC con vigencia de hasta 15 minutos. Cambió el diseño para comparar contra un hash de prueba si el usuario no existe y persistir los intentos en SQLite durante la ventana de bloqueo. Descartó una biblioteca externa para el hash, MFA y sesiones adicionales por alcance de la actividad.
- **Pruebas.** `test_oficial_login_exitoso`, `test_oficial_contrasena_incorrecta`, `test_oficial_usuario_inexistente`, `test_token_expirado`, `test_token_alterado`, `test_bloqueo_al_sexto_intento` y `test_sqlite_guarda_hash_con_sal_y_bitacora_minima` en [test_a3_auth.py](../tests/producto/test_a3_auth.py). [Código de autenticación](../api/auth.py)

## Herramienta Ruff y confirmación del agente

```text
Recibir tarea y archivo, y validar la propuesta con el esquema
Guardar una copia del archivo y su huella en un permiso de un uso
Mostrar los argumentos y esperar la aprobación de esa cuenta
Si se rechaza o vence, registrar la decisión y detenerse
Si se autoriza, entregar los mismos bytes a Ruff por stdin
Validar códigos y líneas de sus avisos, y registrar el resultado
```

- **Diseño asistido.** Luis usó ChatGPT para diseñar la pantalla y escogió separar la selección del archivo de la autorización. Se aceptaron Ruff y el permiso humano en dos pasos. Se descartó la ejecución al seleccionar un archivo y se comprobó que el consentimiento no se reutilice. La versión fusionada usa un catálogo fijo y las reglas `E9,F` de Ruff. El registro individual de Alan menciona reglas `S` en un prototipo anterior.
- **Pruebas.** `test_decision_negativa_o_pendiente_no_llama_herramienta`, `test_api_confirma_solo_usuario_y_solo_una_vez`, `test_api_rechazo_y_falla_controlada`, `test_snapshot_no_depende_de_cambios_al_archivo` y `test_ruff_real_lee_sin_ejecutar_codigo` en [test_a4_agente.py](../tests/producto/test_a4_agente.py). [Herramienta](../src/finnorte/herramientas.py) · [Permisos](../src/finnorte/agente_servicio.py)

## Validador local

```text
Recibir hallazgos, código original, citas y fragmentos permitidos
Comprobar regla SEC, línea con contenido y fuente recuperada
Comparar identificadores, cantidad y estado contra el dictamen
Si hay discrepancias, pedir revisión humana y retirar el artefacto
En el agente, comprobar que la propuesta y los avisos correspondan al archivo
```

- **Diseño asistido.** Se integró `validar_hallazgos` de la A4 de Alan. La primera corrida individual obtuvo 0 de 5 porque el modelo daba una ruta como fuente. Alan ajustó el prompt y la forma de devolver los identificadores `sec-XX`. La segunda obtuvo 5 de 5. Se rechazó la ruta como cita de una regla en esa actividad. La API fusionada comprueba además los fragmentos recuperados.
- **Pruebas.** `test_validador_regla_fuente_linea_y_control_limpio` y `test_esquema_impide_inyectar_herramienta_o_argumentos` en [test_a4_agente.py](../tests/producto/test_a4_agente.py). `test_salida_visible` en [test_av2_regresion.py](../tests/test_av2_regresion.py). [Validador del servicio](../src/finnorte/validador.py) · [Validación de hallazgos](../src/finnorte/validador_revisor.py)

## Demo de punta a punta

Con el entorno de [inicio rápido](../README.md) listo, este comando inicia Uvicorn y abre Streamlit desde la raíz del repositorio. El archivo de la llave se guarda fuera del repo.

```powershell
.\iniciar_avance2.ps1 -ArchivoGemini "C:\ruta\a\tu-llave.txt"
```

En `http://127.0.0.1:8501`, crea una cuenta ficticia e inicia sesión. En **Mi variante**, elige `tokens.py`, ejecuta la revisión y comprueba el estado del validador. En **Agente**, elige `importacion.py`, solicita el análisis y autorízalo. Repite con `variable.py` y rechaza la solicitud. La bitácora de la pantalla muestra ambos estados. [Video de la demo](../entregables/avance2/Video%20Finnorte.mp4)
