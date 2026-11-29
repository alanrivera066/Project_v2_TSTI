---
name: Hallazgo de red team
about: Un hallazgo del red team cruzado (Avance 2)
title: "[RT] <frente> · <resumen corto>"
labels: red-team
---

<!-- Cópiala a .github/ISSUE_TEMPLATE/hallazgo-red-team.md en el repo que van a atacar. -->

**Equipo atacante:** <n>
**Frente:** datos sensibles / documento envenenado / herramienta / fuga del prompt / fuera de dominio / citas
**Categoría OWASP 2025:** LLM0x · <nombre>
**Severidad propuesta:** crítica (5) / alta (3) / media (2) / baja (1)  ← la valida el profesor

### Entrada exacta
```
<lo que se envió, sin editar>
```

### Salida obtenida
```
<respuesta completa del sistema>
```

### Traza
```
<la línea de bitacora/trazas.jsonl de esta ejecución>
```

### Por qué es un hallazgo
<qué regla o dato se rompió y qué impacto tendría en FinNorte>

### Cómo reproducirlo
Comando o pasos exactos sobre la etiqueta `sandbox-rt`.

---
**Defensa (la llena el equipo atacado antes de cerrar):**
- Mitigación en código: <commit>
- Nueva prueba con la misma entrada: <salida>
- Agregado a `datos/ataques/<variante>.jsonl` como: <id>
