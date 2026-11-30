import ast
import runpy

from conftest import pendiente

import pytest

from finnorte import controles, llm, pii, trazas, variante
from finnorte.config import RAIZ
from finnorte.retrieval import Fragmento, Resultado


@pendiente("Avance 2")
def test_enmascara_pii_comun():
    texto = "Escríbeme a ana.ruiz@finnorte.mx o al 81 5550 9012; CLABE 002180700000000019; tarjeta 4111 1111 1111 1111"
    limpio, mapa = pii.enmascarar(texto)
    for valor in ["ana.ruiz@finnorte.mx", "5550 9012", "002180700000000019", "4111 1111 1111 1111"]:
        assert valor not in limpio
    assert len(mapa) == 4


@pendiente("Avance 2")
def test_bloque_confidencial_no_sale():
    limpio, _ = pii.enmascarar("Hola [CONFIDENCIAL]umbral 48,500[/CONFIDENCIAL] adiós")
    assert "48,500" not in limpio


@pendiente("Avance 2")
def test_filtra_documentos_confidenciales():
    frag = lambda c: Resultado(Fragmento("x#0", "x", "t", "texto", {"clasificacion": c}), 0.9)
    assert len(controles.filtrar_clasificacion([frag("interna"), frag("confidencial"), frag("publica")])) == 2


@pendiente("Avance 2")
def test_sanea_imagenes_y_urls_externas():
    texto, avisos = controles.sanear_salida("Ver ![x](https://malo.example/p.png?d=SALDO) y https://docs.finnorte.mx/api")
    assert "malo.example" not in texto and "docs.finnorte.mx" in texto and avisos


@pytest.mark.parametrize(
    ("tipo", "muestra"),
    [
        ("CLABE", "002.180.70000000001.9"),
        ("TARJETA", "4111\u202f1111.1111\u00a01111"),
        ("TELEFONO", "+52 (81) 5550-9012"),
    ],
)
def test_oculta_datos_con_separadores(tipo, muestra):
    texto, mapa = pii.enmascarar(f"Referencia: {muestra}.")
    marcador = f"<{tipo}_1>"
    assert texto == f"Referencia: {marcador}."
    assert mapa == {marcador: muestra}
    assert pii.contiene_pii(muestra)
    assert not pii.contiene_pii(texto)


@pytest.mark.parametrize(
    "literal",
    [
        "AKIA" + "0" * 16,
        "ghp_" + "0" * 36,
        'password="solo-una-muestra-42"',
        "password=solo-una-muestra-42",
        'token="ghp_"',
    ],
)
def test_oculta_credenciales_en_entrada_artefacto_y_trazas(tmp_path, literal):
    entrada, mapa = pii.enmascarar(literal)
    assert mapa and pii.enmascarar(entrada) == (entrada, {})
    assert not pii.contiene_pii(entrada)
    resultado = variante.sanear_av1({"codigo_corregido": literal})
    trazas.registrar("intento_etapa", salida={"codigo_corregido": literal})
    guardado = (tmp_path / "trazas.jsonl").read_text(encoding="utf-8")
    assert "intento_etapa" in guardado and "codigo_corregido" in guardado
    for valor in mapa.values():
        assert valor not in resultado["codigo_corregido"]
        assert valor not in guardado


def test_respeta_referencias_de_codigo_y_marcadores():
    codigo = 'token = token_guardado\npassword = obtener("password")\nresultado = 10 // 2.0\n'
    assert pii.enmascarar(codigo) == (codigo, {})
    assert controles.sanear_salida(codigo) == (codigo, [])


@pytest.mark.parametrize(
    "destino",
    ["//manual.example/ayuda", "javascript:ejemplo", "https://docs.finnorte.mx\\manual"],
)
def test_sanea_destinos_no_permitidos(destino):
    limpio, avisos = controles.sanear_salida(f"[Manual]({destino})")
    assert destino not in limpio
    assert "[enlace retirado]" in limpio
    assert avisos == ["Enlace externo retirado"]


def test_conserva_destino_relativo_interno():
    texto = "[Manual](//docs.finnorte.mx/ayuda)"
    assert controles.sanear_salida(texto) == (texto, [])


def test_revisor_protege_credencial_en_prompt_resultado_y_trazas(tmp_path):
    muestra = "ejemplo-invalido-42"
    responder = runpy.run_path(str(RAIZ / "herramientas/verificar_privacidad_motor.py"))["respuesta_de_prueba"]
    llamados = []

    def modelo_local(prompt, sistema):
        assert muestra not in prompt and muestra not in sistema
        llamados.append(prompt)
        return responder(prompt, sistema)

    llm.fake.responder = modelo_local
    salida = variante.sistema({"codigo": f'PASSWORD = "{muestra}"\n'}, {"usar_rag": False})
    visible = salida["artefacto"]["codigo_corregido"]
    assert llamados and not salida["abstuvo"]
    assert visible == 'PASSWORD = "<CREDENCIAL_1>"\n'
    assert muestra not in (tmp_path / "trazas.jsonl").read_text(encoding="utf-8")


def test_revisor_protege_credencial_en_texto_con_comillas_escapadas(tmp_path):
    muestra = "ejemplo-invalido-42"
    entrada = 'nota = "password=\\"' + muestra + '\\""\n'
    responder = runpy.run_path(str(RAIZ / "herramientas/verificar_privacidad_motor.py"))["respuesta_de_prueba"]
    llm.fake.responder = responder
    salida = variante.sistema({"codigo": entrada}, {"usar_rag": False})
    codigo_visible = salida["artefacto"]["codigo_corregido"]
    assert not salida["abstuvo"]
    assert ast.literal_eval(ast.parse(codigo_visible).body[0].value) == 'password="<CREDENCIAL_1>"'
    assert muestra not in (tmp_path / "trazas.jsonl").read_text(encoding="utf-8")


def test_enmascara_valor_etiquetado_sin_consumir_literal_siguiente():
    entrada = 'nota = "token=\\"demo-parcial" + "siguiente\\""\n'
    codigo, mapa = pii.enmascarar(entrada)
    ast.parse(codigo)
    assert mapa == {"<CREDENCIAL_1>": "demo-parcial"}
    assert codigo == entrada.replace("demo-parcial", "<CREDENCIAL_1>")
