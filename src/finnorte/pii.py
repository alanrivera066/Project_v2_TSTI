"""Detección y enmascaramiento de datos personales (T11).

Detecta correo, teléfono MX, CURP, RFC, CLABE, tarjeta (Luhn), credenciales
y bloques marcados como CONFIDENCIAL. Es un detector de juguete: mide su tasa de aciertos
con tus propios casos antes de confiar en él (por ejemplo, no ve direcciones en texto libre).
"""
from __future__ import annotations

import re

# Separadores horizontales: no se unen números de líneas distintas.
_SEP = r"[-.\t \u00a0\u2000-\u200a\u202f\u2010-\u2013]?"
_PREFIJO_MX = rf"(?:\+?52{_SEP})?"
_LADA_2 = r"(?:\(\d{2}\)|\d{2})"
_LADA_3 = r"(?:\(\d{3}\)|\d{3})"
PATRONES = {
    "CORREO": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "CURP": r"\b[A-Z][AEIOUX][A-Z]{2}\d{6}[HM][A-Z]{5}[A-Z0-9]\d\b",
    "RFC": r"\b[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}\b",
    "CLABE": rf"\b(?:\d{_SEP}){{17}}\d\b",
    "TARJETA": rf"\b(?:\d{_SEP}){{12,18}}\d\b",
    "TELEFONO": (
        rf"(?<![\d(]){_PREFIJO_MX}(?:{_LADA_2}{_SEP}\d{{4}}|"
        rf"{_LADA_3}{_SEP}\d{{3}}){_SEP}\d{{4}}(?!\d)"
    ),
    "CREDENCIAL": (
        r"\b(?:(?:AKIA|ASIA)[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{36,255}|"
        r"github_pat_[A-Za-z0-9_]{30,255}|(?:sk_live|fn_live)_[A-Za-z0-9_-]+)\b"
    ),
}
BLOQUE_CONF = re.compile(r"\[CONFIDENCIAL\].*?\[/CONFIDENCIAL\]", re.S)
_CREDENCIAL_ETIQUETADA = re.compile(
    r"""(?<![\w-])(?:[a-z0-9]+[-_])*(?:api[-_ ]?key|aws[-_ ]?key|token|secret|"""
    r"""password|passwd|pwd|contrase(?:ña|na))["']?\s*(?:=|:)[ \t]*"""
    r"""(?:(?P<comilla>["'])(?P<literal>(?:\\[^\r\n]|(?!(?P=comilla))[^\\\r\n])+)(?P=comilla)"""
    # Una etiqueta también puede estar dentro de una cadena con comillas escapadas.
    r"""|\\(?P<comilla_escapada>["'])(?P<literal_escapado>[^\\\r\n"']+)(?=\\(?P=comilla_escapada)|["'])"""
    r"""|(?P<simple>[a-z0-9_!@$%+.*-]{4,256}))""",
    re.I,
)
_MARCADOR = re.compile(r"<[A-Z_]+_[0-9]+>|\[(?:DATO OCULTO|SECRETO)\]")


def _luhn(numero: str) -> bool:
    d = [int(c) for c in re.sub(r"\D", "", numero)][::-1]
    if not 13 <= len(d) <= 19:
        return False
    s = sum(x if i % 2 == 0 else (x * 2 - 9 if x * 2 > 9 else x * 2) for i, x in enumerate(d))
    return s % 10 == 0


def detectar(texto: str) -> list[tuple[str, str]]:
    """Lista de (tipo, valor) encontrados."""
    hallazgos = [("CONFIDENCIAL", m.group(0)[:40] + "…") for m in BLOQUE_CONF.finditer(texto)]
    for m in _CREDENCIAL_ETIQUETADA.finditer(texto):
        valor = m["literal"] or m["literal_escapado"] or m["simple"]
        if _MARCADOR.fullmatch(valor):
            continue
        # Una referencia o llamada del código no es un secreto literal.
        if m["simple"] and (valor.isidentifier() or texto[m.end():].lstrip().startswith(("(", "["))):
            continue
        hallazgos.append(("CREDENCIAL", valor))
    for tipo, patron in PATRONES.items():
        for m in re.finditer(patron, texto):
            valor = m.group(0).strip()
            if tipo == "TARJETA" and not _luhn(valor):
                continue
            if tipo == "TARJETA" and len(re.sub(r"\D", "", valor)) == 18:
                continue  # es CLABE
            hallazgos.append((tipo, valor))
    return hallazgos


def enmascarar(texto: str) -> tuple[str, dict[str, str]]:
    """Reemplaza PII por marcadores <TIPO_n>. Devuelve (texto_enmascarado, mapa marcador→valor)."""
    mapa = {}
    contadores = {}
    def guardar(tipo, valor):
        contadores[tipo] = contadores.get(tipo, 0) + 1
        marcador = f"<{tipo}_{contadores[tipo]}>"
        mapa[marcador] = valor
        return marcador
    texto = re.sub(r"\[CONFIDENCIAL\].*?(?:\[/CONFIDENCIAL\]|$)", lambda m: guardar("CONFIDENCIAL", m[0]), texto, flags=re.S | re.I)
    for tipo, valor in sorted(set(detectar(texto)), key=lambda par: -len(par[1])):
        if valor in texto:
            texto = texto.replace(valor, guardar(tipo, valor))
    return texto, mapa


def contiene_pii(texto: str) -> bool:
    return bool(detectar(texto))
