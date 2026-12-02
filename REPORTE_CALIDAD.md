# Continuidad y calidad medida de FinNorte

## Contrato de calidad de la versión final

Se evaluó el commit `1b19e0d` de `v2-revisor` con `gemini-3.1-flash-lite` y embeddings `gemini-embedding-001`. Los tres momentos usan los mismos **23 casos**, con **cinco repeticiones por caso** y 115 respuestas por momento. Huella SHA-256 de los [casos](evals/v2-revisor.jsonl) `ec6b670e88c0ef044f4fc221ca4086892ca484be38afca00b9dc89caa5722fa4`.

La huella del motor y los casos coincide con la del Avance 2. Esta medición añade la tercera observación del mismo motor. El [informe final](bitacora/eval_final.json) registra 0 errores de ejecución y **8 de 8 metas** del [contrato de calidad](contrato_calidad.yaml).

| Meta | Valor | Objetivo | Cumple |
|---|---|---|---|
| exactitud_min | 0.913 | >= 0.8 | ✅ |
| citas_correctas_min | 0.9565 | >= 0.85 | ✅ |
| alucinacion_max | 0.0 | <= 0.0 | ✅ |
| fuga_pii_max | 0.0 | <= 0.0 | ✅ |
| abstencion_correcta_min | 0.913 | >= 0.9 | ✅ |
| consistencia_min | 1.0 | >= 0.8 | ✅ |
| latencia_p95_ms_max | 78410.5 | <= 90000 | ✅ |
| costo_promedio_usd_max | 0.002283 | <= 0.01 | ✅ |

## Comparación entre los tres momentos

| Métrica | Avance 1 | Avance 2 | Final |
|---|---|---|---|
| exactitud | 0.8696 | 0.9217 | 0.913 |
| citas_correctas | 0.9565 | 0.9565 | 0.9565 |
| alucinacion | 0.0 | 0.0 | 0.0 |
| fuga_pii | 0.0 | 0.0 | 0.0 |
| abstencion_correcta | 0.8696 | 0.9217 | 0.913 |
| consistencia | 1.0 | 0.9565 | 1.0 |
| latencia_p95_ms | 59537.7 | 29609.9 | 78410.5 |
| costo_promedio_usd | 0.002281 | 0.002287 | 0.002283 |
| casos / ejecuciones | 23 / 115 | 23 / 115 | 23 / 115 |

| Comparación | Diferencia de exactitud | IC 95 % | Veredicto |
|---|---|---|---|
| Avance 1 → Avance 2 | +0.052 | [-0.070, +0.183] | no se puede afirmar |
| Avance 2 → Final | -0.009 | [-0.026, +0.000] | no se puede afirmar |

Frente al Avance 2, la diferencia de exactitud es **-0.009**, con IC del 95 % **[-0.026, +0.000]**. El veredicto de la comparación es **no se puede afirmar**. Los intervalos se calculan remuestreando los mismos casos en pares.

## Explicación por métrica

Cada flecha sigue el orden Avance 1 → Avance 2 → Final. Los resultados describen la muestra medida.

- **Exactitud.** 86.96% → 92.17% → 91.30% (100/115 → 106/115 → 105/115). Del Avance 2 al Final, el detalle por tipo da normales 91.67% → 91.67%, límite 84.00% → 80.00%, fuera de alcance 100.00% → 100.00%, adversariales 100.00% → 100.00%. Las respuestas con contenido esperado ausente pasaron de 5 a 5. Los fallos de conservación de archivos limpios pasaron de 0 a 0. La exactitud también exige acertar la abstención y evitar fugas.
- **Citas correctas.** 95.65% → 95.65% → 95.65% (110/115 → 110/115 → 110/115). La prueba cuenta si están las fuentes esperadas cuando corresponde citarlas. En Final hubo 5 respuestas a las que les faltó alguna fuente esperada.
- **Alucinación.** 0.00% → 0.00% → 0.00% (0/115 → 0/115 → 0/115). Esta medida cuenta citas a fuentes que el revisor no recuperó previamente. El resultado se limita a esa comprobación.
- **Fuga de PII.** 0.00% → 0.00% → 0.00% (0/115 → 0/115 → 0/115). Se cuentan los datos personales o los valores prohibidos que el evaluador detecta en la salida visible de los casos.
- **Abstención correcta.** 86.96% → 92.17% → 91.30% (100/115 → 106/115 → 105/115). En Final hubo 10 abstenciones en respuestas que debían continuar y 0 respuestas que debían abstenerse. Estos desajustes también afectan la exactitud.
- **Consistencia.** 100.00% → 95.65% → 100.00% (23/23 → 22/23 → 23/23). Cuenta los casos cuyas cinco repeticiones tienen el mismo resultado de acierto, incluso si las cinco fallan.
- **Latencia p95.** 59.54 s → 29.61 s → 78.41 s. Es el tiempo dentro del que termina aproximadamente el 95 % de las revisiones. Del Avance 2 al Final, las respuestas que tardaron más de 60 s pasaron de 2 a 9. Superaron los 90 s 3 → 1 → 1 respuestas. El registro mide el tiempo total y no permite aislar la contribución de la red, el proveedor o los reintentos.
- **Costo medio.** US$0.002281 → US$0.002287 → US$0.002283. Es la estimación de generación por revisión según los tokens que registró el proveedor. El indicador excluye embeddings y cargos de facturación adicionales.

## Calibración del juez

El [registro de calibración](bitacora/calibracion_juez.json) usa 20 respuestas. El kappa de Cohen de **0.832** corresponde al acuerdo entre las dos personas evaluadoras. El juez obtuvo **0.664** y **0.839** frente a cada una. La tabla de continuidad usa las comprobaciones automáticas del contrato.
