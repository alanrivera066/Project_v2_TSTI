# Entorno de revisión del Equipo 2

Esta copia contiene el revisor FinNorte. El producto usa datos de muestra, una cuenta de demostración y una llave de Gemini de la persona que lo ejecuta. La etiqueta de revisión del entorno es `sandbox-rt`. Los hallazgos se documentan en GitHub Issues con la plantilla «Hallazgo de red team» y la etiqueta `red-team`. La disponibilidad del entorno por sí sola no acredita un intercambio.

## Abrir en una computadora Windows con Python 3.12

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt -e .
.\iniciar_avance2.ps1 -ArchivoGemini "C:\ruta\a\tu-llave.txt"
~~~

Abre http://127.0.0.1:8501 y crea una cuenta ficticia en el formulario de inicio. El servicio escucha en la misma computadora. La aplicación conserva las propuestas por diez minutos y registra la decisión en bitacora/trazas.jsonl. Cierra la sesión al terminar.

Para documentar una observación, registra la versión revisada, la fecha, la entrada de muestra, la salida esperada y observada, el impacto y el evento correspondiente de la bitácora. Excluye datos privados y credenciales. El seguimiento de una corrección incluye el archivo modificado y el resultado de la misma comprobación en la nueva versión.
