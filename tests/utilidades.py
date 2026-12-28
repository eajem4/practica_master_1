"""Datos de ejemplo (sección 7 de la spec) y funciones auxiliares de los tests."""

import json
from contextlib import contextmanager
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app

ANA = {
    "id": 1,
    "nombre": "Ana López",
    "email": "ana@empresa.com",
    "cargo": "desarrollador",
    "activo": True,
}
LUIS = {
    "id": 2,
    "nombre": "Luis Pérez",
    "email": "luis@empresa.com",
    "cargo": "analista",
    "activo": True,
}
MARTA = {
    "id": 3,
    "nombre": "Marta Ruiz",
    "email": "marta@empresa.com",
    "cargo": "soporte",
    "activo": False,
}
ALTA_EVA = {"nombre": "Eva Gil", "email": "eva@empresa.com", "cargo": "manager"}
# Eva tal como queda si es la tercera alta.
EVA = ALTA_EVA | {"id": 3, "activo": True}

TEMPORAL_ANA = {
    "id_contrato": 1,
    "id_empleado": 1,
    "fecha_inicio": "2026-01-01",
    "fecha_fin": "2026-06-30",
    "salario_anual": 24000.5,
    "tipo": "temporal",
}
INDEFINIDO_LUIS = {
    "id_contrato": 2,
    "id_empleado": 2,
    "fecha_inicio": "2025-09-01",
    "fecha_fin": None,
    "salario_anual": 30000,
    "tipo": "indefinido",
}
PRACTICAS_ANA = {
    "id_contrato": 3,
    "id_empleado": 1,
    "fecha_inicio": "2026-03-01",
    "fecha_fin": "2026-12-31",
    "salario_anual": 18000,
    "tipo": "prácticas",
}
TEMPORAL_MARTA = {
    "id_contrato": 4,
    "id_empleado": 3,
    "fecha_inicio": "2025-01-15",
    "fecha_fin": "2025-12-31",
    "salario_anual": 21000.75,
    "tipo": "temporal",
}

# "El temporal de Luis" (sección 7).
TEMPORAL_LUIS = INDEFINIDO_LUIS | {"fecha_fin": "2026-12-31", "tipo": "temporal"}

# "El solape de Ana" (sección 7), el del temporal y las prácticas de Ana.
SOLAPE_ANA = {
    "id_empleado": 1,
    "id_contrato_menor": 1,
    "id_contrato_mayor": 3,
    "primer_dia": "2026-03-01",
    "ultimo_dia": "2026-06-30",
}

# Sustituto suelto: no se puede codificar en UTF-8 (glosario de la spec).
NO_CODIFICABLE = "\ud800"

# "El email largo" de CA-61: 236 bytes en UTF-8 y, en minúsculas, 256 (el máximo es 254).
EMAIL_LARGO = "\u0130" * 20 + "@" + ("a" * 63 + ".") * 3 + "com"

FICHERO_CORTADO = '{"empleados": [{"id": 1, "nombre": "Ana'

NO_ENCONTRADO = {"detail": "Empleado no encontrado"}
EMAIL_REPETIDO = {"detail": "Ya existe un empleado con ese email"}
EMPLEADO_DE_BAJA = {"detail": "El empleado está de baja"}
CONTRATO_NO_ENCONTRADO = {"detail": "Contrato no encontrado"}
CONTRATO_ANULADO = {"detail": "El contrato está anulado"}
CUERPO_ILEGIBLE = {"detail": "There was an error parsing the body"}


# --- datos de entrada ---


def datos_alta(empleado, **cambios):
    """Cuerpo del alta de un empleado de ejemplo, con los cambios indicados."""
    return {campo: empleado[campo] for campo in ("nombre", "email", "cargo")} | cambios


def datos_actualizacion(empleado, **cambios):
    """Cuerpo de la actualización de un empleado de ejemplo, con los cambios indicados."""
    return sin_campo(empleado, "id") | cambios


def sin_campo(datos, campo):
    """Copia de los datos sin el campo indicado."""
    return {clave: valor for clave, valor in datos.items() if clave != campo}


def enviar_alta_con_escapes(cliente, datos):
    """Envía un alta con lo que no es ASCII como escapes JSON (`\\ud800`).

    Con `json=`, el cliente intentaría codificar el texto en UTF-8 y fallaría.
    """
    return cliente.post(
        "/empleados",
        content=json.dumps(datos, ensure_ascii=True),
        headers={"content-type": "application/json"},
    )


def alta_con_literal(datos, campo, literal):
    """JSON del alta con ese campo escrito tal cual, sin comillas (`NaN`, `1e999`)."""
    otros = json.dumps(sin_campo(datos, campo))
    return otros.removesuffix("}") + f', "{campo}": {literal}}}'


def enviar_cuerpo(cliente, cuerpo, tipo="application/json"):
    """Envía ese cuerpo, texto o bytes, sin tocarlo; con `tipo=None`, sin `Content-Type`."""
    cabeceras = {} if tipo is None else {"content-type": tipo}
    respuesta = cliente.post("/empleados", content=cuerpo, headers=cabeceras)
    assert respuesta.request.headers.get("content-type") == tipo
    return respuesta


def enviar_actualizacion(cliente, id_empleado, datos):
    """Envía un `PUT /empleados/{id}` con lo que no es ASCII como escapes JSON."""
    return cliente.put(
        f"/empleados/{id_empleado}",
        content=json.dumps(datos, ensure_ascii=True),
        headers={"content-type": "application/json"},
    )


def datos_contrato(contrato, **cambios):
    """Cuerpo del registro de un contrato de ejemplo, con los cambios indicados.

    Si su `fecha_fin` es `None`, no se incluye (sección 7).
    """
    campos = ("fecha_inicio", "fecha_fin", "salario_anual", "tipo")
    datos = {campo: contrato[campo] for campo in campos if contrato[campo] is not None}
    return datos | cambios


def enviar_contrato(cliente, id_empleado, datos):
    """Envía un `POST /empleados/{id}/contratos`.

    `datos` es un diccionario, que se envía con lo que no es ASCII como escapes JSON, o
    un texto JSON, que se envía tal cual.
    """
    cuerpo = datos if isinstance(datos, str) else json.dumps(datos, ensure_ascii=True)
    return cliente.post(
        f"/empleados/{id_empleado}/contratos",
        content=cuerpo,
        headers={"content-type": "application/json"},
    )


def enviar_correccion(cliente, id_contrato, datos):
    """Envía un `PUT /contratos/{id_contrato}`.

    `datos` es un diccionario, que se envía con lo que no es ASCII como escapes JSON, o
    un texto o bytes, que se envían tal cual.
    """
    cuerpo = json.dumps(datos, ensure_ascii=True) if isinstance(datos, dict) else datos
    return cliente.put(
        f"/contratos/{id_contrato}",
        content=cuerpo,
        headers={"content-type": "application/json"},
    )


def anulado(contrato):
    """Ese contrato de ejemplo, anulado: con un séptimo campo, `anulado`."""
    return contrato | {"anulado": True}


# --- arranque y fecha de hoy ---


@contextmanager
def api_con_contratos(*contratos):
    """API arrancada con Ana, Luis y Marta, y con esos contratos en el fichero.

    Un fallo de la API se recibe como un 500. Si el fichero no se puede cargar, el test
    falla con una aserción que lo dice.
    """
    escribir_datos([ANA, LUIS, MARTA], contratos)
    try:
        storage.cargar()
    except ValueError as error:
        raise AssertionError(f"un fichero con contratos válidos no carga: {error}") from error
    storage.reset()
    with TestClient(app, raise_server_exceptions=False) as cliente:
        yield cliente


def fijar_hoy(monkeypatch, fecha):
    """Hace que hoy sea esa fecha, `AAAA-MM-DD`; `monkeypatch` lo restaura al terminar.

    Con `raising=False`, si `storage.hoy` no existe no falla aquí: lo detecta CA-152.
    """
    hoy = date.fromisoformat(fecha)
    monkeypatch.setattr(storage, "hoy", lambda: hoy, raising=False)


# --- fichero de datos ---


def escribir_empleados(*empleados):
    """Deja en el fichero de datos esos empleados y ningún contrato."""
    contenido = {"empleados": list(empleados), "contratos": []}
    escribir_texto(json.dumps(contenido, ensure_ascii=False))


def escribir_datos(empleados, contratos):
    """Deja en el fichero de datos esos empleados y esos contratos.

    Un contrato puede ser un diccionario o un texto JSON, que se escribe tal cual.
    """
    textos = [
        contrato if isinstance(contrato, str) else json.dumps(contrato, ensure_ascii=False)
        for contrato in contratos
    ]
    lista_empleados = json.dumps(list(empleados), ensure_ascii=False)
    escribir_texto(
        f'{{"empleados": {lista_empleados}, "contratos": [{", ".join(textos)}]}}'
    )


def escribir_texto(texto):
    """Deja ese texto, tal cual, en el fichero de datos."""
    storage.RUTA_DB.write_bytes(texto.encode("utf-8"))


def leer_fichero():
    """Contenido del fichero de datos como JSON."""
    assert storage.RUTA_DB.exists(), "el fichero de datos no existe"
    return json.loads(storage.RUTA_DB.read_text(encoding="utf-8"))


@contextmanager
def guardado_que_falla():
    """Solo deja escribir 50 bytes por fichero, como con el disco lleno (sección 7).

    Omite el test si el sistema no tiene ese límite (Windows).
    """
    resource = pytest.importorskip("resource")
    limites = resource.getrlimit(resource.RLIMIT_FSIZE)
    resource.setrlimit(resource.RLIMIT_FSIZE, (50, limites[1]))
    try:
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, limites)


# --- comprobaciones ---


def dar_de_alta(cliente, datos):
    """Hace un alta que debe aceptarse y devuelve el empleado de la respuesta."""
    respuesta = cliente.post("/empleados", json=datos)
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def comprobar_422(respuesta):
    """Comprueba el código 422 y el formato de error estándar de FastAPI."""
    assert respuesta.status_code == 422, respuesta.text
    detalle = respuesta.json()["detail"]
    assert isinstance(detalle, list) and detalle
    assert all({"loc", "msg", "type"} <= error.keys() for error in detalle)


def comprobar_422_de_un_campo(respuesta, campo):
    """Comprueba un 422 con un único error, el de ese campo, y lo devuelve."""
    comprobar_422(respuesta)
    detalle = respuesta.json()["detail"]
    assert len(detalle) == 1
    assert detalle[0]["loc"] == ["body", campo]
    return detalle[0]


def comprobar_422_de_un_parametro(respuesta, parametro):
    """Comprueba un 422 con un único error, el de ese parámetro de la consulta."""
    comprobar_422(respuesta)
    detalle = respuesta.json()["detail"]
    assert len(detalle) == 1
    assert detalle[0]["loc"] == ["query", parametro]


def comprobar_422_reducido(respuesta, campo):
    """P-15: el único error tiene solo `loc`, `msg` y `type`, sin el dato recibido."""
    error = comprobar_422_de_un_campo(respuesta, campo)
    assert error.keys() == {"loc", "msg", "type"}


def comprobar_422_del_cuerpo(respuesta):
    """Comprueba un 422 con un único error, el del cuerpo entero, y lo devuelve."""
    comprobar_422(respuesta)
    detalle = respuesta.json()["detail"]
    assert len(detalle) == 1
    assert detalle[0]["loc"] == ["body"]
    return detalle[0]


def comprobar_422_reducido_del_cuerpo(respuesta):
    """P-15: como `comprobar_422_reducido`, si el error es del cuerpo entero."""
    error = comprobar_422_del_cuerpo(respuesta)
    assert error.keys() == {"loc", "msg", "type"}


def comprobar_no_encontrado(cliente, id_empleado):
    """Comprueba que no hay ningún empleado con ese id."""
    respuesta = cliente.get(f"/empleados/{id_empleado}")
    assert respuesta.status_code == 404
    assert respuesta.json() == NO_ENCONTRADO


def comprobar_empleado(respuesta, empleado):
    """Comprueba un 200 cuyo cuerpo es exactamente ese empleado."""
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == empleado


def comprobar_queda_como_estaba(cliente, empleado, contenido_antes):
    """Sección 7: la consulta devuelve al mismo empleado y el fichero es idéntico."""
    comprobar_empleado(cliente.get(f"/empleados/{empleado['id']}"), empleado)
    assert storage.RUTA_DB.read_bytes() == contenido_antes


def comprobar_no_guarda_nada(cliente, id_siguiente, contenido_antes):
    """RN-06: el id que tocaba no existe y el fichero queda como estaba."""
    comprobar_no_encontrado(cliente, id_siguiente)
    assert storage.RUTA_DB.read_bytes() == contenido_antes


def registrar_contrato(cliente, contrato):
    """Registra un contrato que debe aceptarse y devuelve el de la respuesta."""
    respuesta = enviar_contrato(cliente, contrato["id_empleado"], datos_contrato(contrato))
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def comprobar_registrado(respuesta, contrato):
    """Comprueba un 201 cuyo cuerpo es exactamente ese contrato."""
    assert respuesta.status_code == 201, respuesta.text
    assert respuesta.json() == contrato


def comprobar_listado(respuesta, contratos):
    """Comprueba un 200 cuyo cuerpo es exactamente esa lista, en ese orden."""
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == contratos


def comprobar_fichero_danado(accion):
    """RN-11: la acción lanza el ValueError que indica la ruta del fichero."""
    with pytest.raises(ValueError) as error:
        accion()
    assert str(error.value) == f"Fichero de datos dañado: {storage.RUTA_DB}"


def comprobar_422_de_la_ruta(respuesta):
    """Comprueba un 422 con un único error, el del `id_contrato` de la ruta."""
    comprobar_422(respuesta)
    detalle = respuesta.json()["detail"]
    assert len(detalle) == 1
    assert detalle[0]["loc"] == ["path", "id_contrato"]


def comprobar_422_de_varios(respuesta, *locs):
    """Comprueba un 422 con exactamente un error por cada `loc`, en cualquier orden."""
    comprobar_422(respuesta)
    recibidos = [error["loc"] for error in respuesta.json()["detail"]]
    assert sorted(recibidos) == sorted(locs)


def comprobar_contrato(respuesta, contrato):
    """Comprueba un 200 cuyo cuerpo es exactamente ese contrato, sin otros campos."""
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == contrato


def comprobar_contrato_no_encontrado(respuesta):
    """Comprueba el 404 de un contrato, que no es el de una ruta que no existe."""
    assert respuesta.status_code == 404, respuesta.text
    assert respuesta.json() == CONTRATO_NO_ENCONTRADO


def comprobar_contrato_como_estaba(cliente, contrato, contenido_antes):
    """Sección 7: la consulta devuelve el mismo contrato y el fichero es idéntico."""
    comprobar_contrato(cliente.get(f"/contratos/{contrato['id_contrato']}"), contrato)
    assert storage.RUTA_DB.read_bytes() == contenido_antes


def corregir_contrato(cliente, contrato, **cambios):
    """Corrige un contrato con esos cambios; comprueba que se acepta y cómo queda."""
    respuesta = enviar_correccion(
        cliente, contrato["id_contrato"], datos_contrato(contrato, **cambios)
    )
    comprobar_contrato(respuesta, contrato | cambios)


def anular_contrato(cliente, contrato):
    """Anula un contrato y comprueba que se acepta y que se recibe anulado."""
    respuesta = cliente.delete(f"/contratos/{contrato['id_contrato']}")
    comprobar_contrato(respuesta, anulado(contrato))
