# Revisor FinNorte · FinNorte Code Reviewer

Equipo 2 · LSCA2318 · Entrega final · `v2-revisor`

[Español](#español) · [English](#english)

## Español

### Problema y demo

FinNorte ayuda a revisar archivos Python con las reglas internas del proyecto. Después de iniciar sesión, la persona envía código y recibe un dictamen con regla, línea y fuente. Los parches requieren revisión humana. El agente también puede proponer un análisis estático con Ruff, que la persona decide autorizar o rechazar.

[Demo de FinNorte · 3 min](entregables/final/Video%20Finnorte%203min.mp4) · [Presentación final del equipo · 23:12](https://drive.google.com/file/d/1__aEcyNNqhQ8NwSBOi2fLELVlHLc0EM4/view?usp=sharing)

### Cómo correrlo en tres comandos

Desde la raíz del repositorio en Windows con Python 3.12 y una llave de Gemini guardada en un archivo fuera del repo:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt -e .
.\iniciar_avance2.ps1 -ArchivoGemini "C:\ruta\a\tu-llave.txt"
```

Abre `http://127.0.0.1:8501`, crea una cuenta ficticia e inicia sesión. Revisa `tokens.py` en **Mi variante**. En **Agente**, solicita analizar un archivo y elige autorizar o rechazar. Pulsa Ctrl+C para detener la demo. [Recorrido de punta a punta](docs/COMPONENTES.md#demo-de-punta-a-punta)

### Arquitectura

Streamlit se comunica con FastAPI mediante un token de sesión. El motor recupera reglas, usa Gemini en cuatro etapas y comprueba la salida con validadores locales. El agente espera el permiso de la persona antes de iniciar Ruff. La bitácora conserva evidencia y GitHub Actions verifica las pruebas y el contrato.

![Diagrama del revisor, el agente y la integración continua](docs/arquitectura.png)

[Arquitectura y costo](docs/ARQUITECTURA_Y_COSTO.md) · [Componentes y pruebas](docs/COMPONENTES.md)

### Métricas contra el contrato

Avance 1, Avance 2 y Final usaron 23 casos y cinco repeticiones por caso. En el Final, **las ocho metas se cumplieron**. La diferencia de exactitud frente al Avance 2 fue de −0.009, con IC del 95 % de [−0.026, 0.000]. El intervalo incluye cero. [Comparación y metodología](REPORTE_CALIDAD.md)

| Métrica | Final | Objetivo |
|---|---:|---:|
| Exactitud | 91.30 % | ≥ 80 % |
| Citas correctas | 95.65 % | ≥ 85 % |
| Alucinación de fuentes | 0 % | 0 % |
| Fuga de PII detectada | 0 % | 0 % |
| Abstención correcta | 91.30 % | ≥ 90 % |
| Consistencia | 100 % | ≥ 80 % |
| Latencia p95 | 78.41 s | ≤ 90 s |
| Costo medio de generación | US$0.002283 | ≤ US$0.01 |

### Seguridad y tendencias

El flujo enmascara los datos personales que reconoce, excluye documentos confidenciales del índice y verifica que cada cita corresponda al contexto recuperado. Ruff analiza el archivo autorizado después de la confirmación. El ensayo de indisponibilidad de Gemini mostró un mensaje de error en la interfaz y devolvió HTTP 503. [Controles probados](tests/test_av2_seguridad.py) · [Regresión de defensa](bitacora/s6_despues_regresion.json) · [Ensayo de caída](docs/ARQUITECTURA_Y_COSTO.md#4-plan-b-por-etapa)

**Radar del equipo.** Estamos probando RAG avanzado. Para futuras revisiones evaluamos agentes, modelos de razonamiento y modelos pequeños. Mantenemos en vigilancia la multimodalidad porque el dictamen necesita citar líneas exactas del archivo Python.

En un piloto de 10 consultas, una por regla, comparamos la búsqueda vectorial con una búsqueda híbrida que añade BM25. La regla correcta apareció en primer lugar en **4/10 consultas con búsqueda vectorial y 5/10 con búsqueda híbrida**. El MRR@6 subió de **0.5833 a 0.6483**. Antes de cambiar el motor, repetiremos la comparación con consultas nuevas y embeddings de Gemini. [Radar y resultados por regla](RIESGOS_Y_TENDENCIAS.md)

### Habilidades demostradas

- **Integración de producto.** Interfaz con sesión, validación del servicio y confirmación humana. [Código del servicio](api/producto.py) · [Pruebas](tests/producto/)
- **Revisión con fuentes.** Recuperación de reglas internas, prompts por etapa y verificación local del dictamen. [Motor](src/finnorte/variante.py) · [Validador](src/finnorte/validador.py)
- **Evaluación reproducible.** Comparación con intervalo de confianza, calibración del juez y comprobaciones automáticas. [Reporte de calidad](REPORTE_CALIDAD.md) · [Calibración](bitacora/calibracion_juez.json) · [GitHub Actions](https://github.com/alanrivera066/Project_v2_TSTI/actions/workflows/ci.yml)
- **Uso documentado de IA.** Decisiones aceptadas, ajustadas y rechazadas durante la implementación. [Bitácora de IA](ai_log.md) · [Componentes](docs/COMPONENTES.md)

### Equipo y credenciales

| Integrante | Aportación |
|---|---|
| Luis | Etapa de detección, integración de la interfaz y la API, y operación de la demo. |
| Alan | Explicación con fuentes, validación de hallazgos, comparación de versiones, calibración y comprobaciones automáticas. |
| César | Etapa de parches, controles de protección de datos y evidencia de defensa. |
| Kevin | Etapa de dictamen y coordinación del reporte, la narración de la demo y la entrega. |

[Roles y procedencia de la integración](equipo.md) · [Materiales del Avance 2](entregables/avance2/) · [Avance 1](https://github.com/alanrivera066/Project_v2_TSTI/tree/avance1)

Alan Mauricio Rivera Garza obtuvo la insignia **AWS Academy Graduate – Generative AI Foundations**, acreditación de formación de la A5. [Insignia en Credly](https://www.credly.com/badges/0bd0c0d7-f102-4e2e-b1f8-c2f8f42ab836)

Kevin Adrian Morales Palomo obtuvo la insignia **AWS Academy Graduate – Generative AI Foundations**, acreditación de formación de la A5. [Insignia en Credly](https://www.credly.com/badges/a0476a56-49d1-4860-9f02-d825e9e1824e/public_url)

César Eduardo Valdez Pinto obtuvo la insignia **AWS Academy Graduate – Generative AI Foundations** en la A5. [Insignia en Credly](https://www.credly.com/badges/cf897c30-ad35-429a-acc4-cdb1b09e8f6e/public_url)

Luis Alfonso Juárez Amaro obtuvo la insignia **AWS Academy Graduate – Generative AI Foundations** en la A5. [Insignia en Credly](https://www.credly.com/badges/d44db3ce-7e21-4a1d-8c33-80a88605bd9e/public_url)

## English

### Problem and demo

FinNorte helps reviewers check Python code against the project's internal rules. After signing in, a user submits code and receives findings with a rule, line and source. Suggested patches require human review. The agent can also propose a static check with Ruff, which the user can approve or reject.

[FinNorte demo · 3 min](entregables/final/Video%20Finnorte%203min.mp4) · [Final team presentation · 23:12](https://drive.google.com/file/d/1__aEcyNNqhQ8NwSBOi2fLELVlHLc0EM4/view?usp=sharing)

### Run it in three commands

From the repository root on Windows, use Python 3.12 and a Gemini key saved in a file outside the repository:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt -e .
.\iniciar_avance2.ps1 -ArchivoGemini "C:\path\to\your-key.txt"
```

Open `http://127.0.0.1:8501`, create a test account and sign in. Review `tokens.py` in **Mi variante**. In **Agente**, request static analysis for a sample and approve or reject it. Press Ctrl+C to stop the demo. [End-to-end walkthrough](docs/COMPONENTES.md#demo-de-punta-a-punta)

### Architecture

Streamlit sends authenticated requests to FastAPI. The review engine retrieves rules, calls Gemini in four stages and checks the output with local validators. The agent waits for confirmation before running Ruff. The event log stores evidence, and GitHub Actions runs tests and checks the quality contract. [Component diagram](docs/arquitectura.png) · [Architecture and costs](docs/ARQUITECTURA_Y_COSTO.md)

### Metrics against the contract

Milestone 1, Milestone 2 and the Final used the same 23 cases, with five runs per case. The Final met **all eight targets**.

| Metric | Final | Target |
|---|---:|---:|
| Accuracy | 91.30% | ≥ 80% |
| Correct citations | 95.65% | ≥ 85% |
| Source hallucination | 0% | 0% |
| Detected PII leakage | 0% | 0% |
| Correct abstention | 91.30% | ≥ 90% |
| Consistency | 100% | ≥ 80% |
| p95 latency | 78.41 s | ≤ 90 s |
| Mean generation cost | US$0.002283 | ≤ US$0.01 |

The accuracy difference from Milestone 2 was −0.009. Its 95% confidence interval, [−0.026, 0.000], includes zero. [Quality report and methods](REPORTE_CALIDAD.md)

### Security and trends

The workflow masks recognized personal data, excludes confidential documents from the index and checks citations against retrieved sources. Ruff processes the authorized file after confirmation. In the Gemini outage trial the API returned HTTP 503 and the interface displayed a readable error. [Privacy tests](tests/test_av2_seguridad.py) · [Defensive regression](bitacora/s6_despues_regresion.json) · [Outage trial](docs/ARQUITECTURA_Y_COSTO.md#4-plan-b-por-etapa)

**Team radar.** We are testing advanced RAG and evaluating agents, reasoning models and small models for future reviews. We are monitoring multimodal input because each finding must cite an exact line in the Python file.

In a pilot with 10 queries, one per rule, we compared vector search with hybrid search that adds BM25. The correct rule ranked first for **4/10 queries with vector search and 5/10 with hybrid search**. MRR@6 rose from **0.5833 to 0.6483**. Before changing the reviewer, we will repeat the comparison with new queries and Gemini embeddings. [Radar and per-rule results](RIESGOS_Y_TENDENCIAS.md)

### Skills demonstrated

- **Product integration.** Authenticated interface, service validation and human confirmation. [Service code](api/producto.py) · [Product tests](tests/producto/)
- **Source-grounded review.** Rule retrieval, staged prompts and local verification. [Review engine](src/finnorte/variante.py) · [Validator](src/finnorte/validador.py)
- **Reproducible evaluation.** Confidence intervals, judge calibration and automated checks. [Quality report](REPORTE_CALIDAD.md) · [Calibration](bitacora/calibracion_juez.json) · [GitHub Actions](https://github.com/alanrivera066/Project_v2_TSTI/actions/workflows/ci.yml)
- **Documented AI assistance.** Decisions the team accepted, modified or rejected during development. [AI log](ai_log.md) · [Components](docs/COMPONENTES.md)

### Team and credentials

| Member | Contribution |
|---|---|
| Luis | Detection stage, interface and API integration, and demo operation. |
| Alan | Source-grounded explanations, findings validation, version comparison, calibration and automated checks. |
| César | Patch stage, data protection controls and defense evidence. |
| Kevin | Final review summary stage and coordination of the report, demo narration and delivery. |

[Team roles and integration sources](equipo.md) · [Milestone 2 materials](entregables/avance2/) · [Milestone 1](https://github.com/alanrivera066/Project_v2_TSTI/tree/avance1)

Alan Mauricio Rivera Garza earned the **AWS Academy Graduate – Generative AI Foundations** training badge for Activity 5. [Badge on Credly](https://www.credly.com/badges/0bd0c0d7-f102-4e2e-b1f8-c2f8f42ab836)

Kevin Adrian Morales Palomo earned the **AWS Academy Graduate – Generative AI Foundations** training badge for Activity 5. [Badge on Credly](https://www.credly.com/badges/a0476a56-49d1-4860-9f02-d825e9e1824e/public_url)

Cesar Eduardo Valdez Pinto earned the AWS Academy Graduate – Generative AI Foundations training badge for Activity 5. Badge on Credly [https://www.credly.com/badges/cf897c30-ad35-429a-acc4-cdb1b09e8f6e/public_url](https://www.credly.com/badges/cf897c30-ad35-429a-acc4-cdb1b09e8f6e/public_url)

Luis Alfonso Juárez Amaro earned the **AWS Academy Graduate – Generative AI Foundations** training badge for Activity 5. [Badge on Credly](https://www.credly.com/badges/d44db3ce-7e21-4a1d-8c33-80a88605bd9e/public_url)

