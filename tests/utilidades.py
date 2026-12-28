"""Datos de ejemplo (sección 7 de la spec) y funciones auxiliares de los tests."""

import json
import sqlite3
import stat
import subprocess
import sys
import threading
from contextlib import closing, contextmanager
from datetime import date
from pathlib import Path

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

TRES_EMPLEADOS = [ANA, LUIS, MARTA]
CUATRO_CONTRATOS = [TEMPORAL_ANA, INDEFINIDO_LUIS, PRACTICAS_ANA, TEMPORAL_MARTA]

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

# Columnas de las dos tablas del fichero de datos (sección 4).
COLUMNAS = {
    "empleados": ("id", "nombre", "email", "cargo", "activo"),
    "contratos": (
        "id_contrato",
        "id_empleado",
        "fecha_inicio",
        "fecha_fin",
        "salario_anual",
        "tipo",
        "anulado",
    ),
}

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
def api_con_contratos(*contratos, sin_restricciones=False):
    """API arrancada con Ana, Luis y Marta, y con esos contratos en el fichero.

    Un fallo de la API se recibe como un 500.
    """
    escribir_datos(TRES_EMPLEADOS, contratos, sin_restricciones)
    with TestClient(app, raise_server_exceptions=False) as cliente:
        yield cliente


def fijar_hoy(monkeypatch, fecha):
    """Hace que hoy sea esa fecha, `AAAA-MM-DD`; `monkeypatch` lo restaura al terminar.

    Con `raising=False`, si `storage.hoy` no existe no falla aquí: lo detecta CA-152.
    """
    hoy = date.fromisoformat(fecha)
    monkeypatch.setattr(storage, "hoy", lambda: hoy, raising=False)


# --- fichero de datos ---


@contextmanager
def abrir_fichero(modo="rw"):
    """Conexión con el fichero de datos, que tiene que existir; guarda y cierra al salir.

    `modo` es el de las URI de SQLite: `ro`, `rw` o, para crearlo, `rwc`.
    """
    uri = f"{storage.RUTA_DB.absolute().as_uri()}?mode={modo}"
    with closing(sqlite3.connect(uri, uri=True)) as conexion, conexion:
        yield conexion


def crear_tablas_sin_restricciones():
    """Crea las "tablas sin restricciones" de la sección 7.

    Las columnas no declaran tipo: así SQLite guarda cada valor sin convertirlo.
    """
    with abrir_fichero("rwc") as conexion:
        for tabla, columnas in COLUMNAS.items():
            conexion.execute(f"CREATE TABLE {tabla} ({', '.join(columnas)})")


def escribir_empleados(*empleados, sin_restricciones=False):
    """Deja en el fichero de datos esos empleados y ningún contrato."""
    escribir_datos(empleados, [], sin_restricciones)


def escribir_datos(empleados, contratos, sin_restricciones=False):
    """Sustituye el fichero de datos por otro con esas filas, insertadas en ese orden.

    Un dato que falta se guarda como `NULL`, salvo `anulado`, que se guarda como 0. Usa
    las tablas de `storage.crear_tablas()`, salvo si se piden sin restricciones o si los
    ids no van de menor a mayor, porque una clave primaria podría reordenar las filas.
    """
    ids = [empleado["id"] for empleado in empleados]
    ids_contrato = [contrato["id_contrato"] for contrato in contratos]
    en_orden = ids == sorted(ids) and ids_contrato == sorted(ids_contrato)
    storage.RUTA_DB.unlink(missing_ok=True)
    if sin_restricciones or not en_orden:
        crear_tablas_sin_restricciones()
    else:
        storage.crear_tablas()
    with abrir_fichero() as conexion:
        insertar(conexion, "empleados", empleados)
        insertar(
            conexion, "contratos", [{"anulado": False} | contrato for contrato in contratos]
        )


def insertar(conexion, tabla, filas):
    """Inserta esas filas en la tabla, en ese orden."""
    columnas = COLUMNAS[tabla]
    marcas = ", ".join("?" for _ in columnas)
    conexion.executemany(
        f"INSERT INTO {tabla} ({', '.join(columnas)}) VALUES ({marcas})",
        [[fila.get(columna) for columna in columnas] for fila in filas],
    )


def escribir_texto(texto):
    """Deja ese texto, tal cual, en el fichero de datos, que no será de SQLite."""
    storage.RUTA_DB.write_bytes(texto.encode("utf-8"))


def cambiar_fichero(sentencia):
    """Ejecuta esa sentencia SQL en el fichero, como haría otro programa (sección 7)."""
    with abrir_fichero() as conexion:
        conexion.execute(sentencia)


def cortar_fichero():
    """Quita al fichero la segunda mitad de sus bytes, al menos una página entera."""
    contenido = storage.RUTA_DB.read_bytes()
    mitad = len(contenido) // 2
    assert len(contenido) - mitad >= 4096, "falta menos de una página de SQLite"
    storage.RUTA_DB.write_bytes(contenido[:mitad])


def leer_fichero():
    """Contenido del fichero de datos, escrito como en las respuestas (sección 7).

    Cada tabla se lee en el orden de su id. Un 0 o un 1 en `activo` o en `anulado` es un
    booleano, y `anulado` solo aparece si no es 0; cualquier otro valor queda como está.
    """
    assert storage.RUTA_DB.exists(), "el fichero de datos no existe"
    contenido = {}
    with abrir_fichero("ro") as conexion:
        for tabla, columnas in COLUMNAS.items():
            filas = conexion.execute(
                f"SELECT {', '.join(columnas)} FROM {tabla} ORDER BY {columnas[0]}"
            )
            contenido[tabla] = [
                como_respuesta(dict(zip(columnas, fila, strict=True))) for fila in filas
            ]
    return contenido


def como_respuesta(fila):
    """Esa fila del fichero, con los booleanos como en las respuestas."""
    for columna in ("activo", "anulado"):
        if type(fila.get(columna)) is int and fila[columna] in (0, 1):
            fila[columna] = bool(fila[columna])
    if fila.get("anulado") is False:
        del fila["anulado"]
    return fila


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


@contextmanager
def fichero_bloqueado(modo="EXCLUSIVE", segundos=None):
    """Otra conexión bloquea el fichero de datos (sección 7).

    `EXCLUSIVE` no deja ni leerlo; `IMMEDIATE`, solo impide escribir. El bloqueo termina
    al salir o, si se indican, cuando pasan esos segundos, desde otro hilo.

    Mientras dura, el test no puede leer el fichero directamente: en Linux, abrirlo y
    cerrarlo en el mismo proceso puede soltar el bloqueo.
    """
    conexion = sqlite3.connect(
        storage.RUTA_DB, isolation_level=None, check_same_thread=False
    )
    with closing(conexion):
        conexion.execute(f"BEGIN {modo}")
        if segundos is None:
            yield
            conexion.rollback()
            return
        temporizador = threading.Timer(segundos, conexion.rollback)
        temporizador.start()
        try:
            yield
        finally:
            temporizador.join()


@contextmanager
def sin_permiso(ruta, permisos, intentar):
    """Deja la ruta con esos permisos y los restaura siempre al salir.

    `intentar` hace lo que ya no se debe poder hacer. Si aun así puede, como con `root` o
    en Windows, el test no probaría nada y se omite.
    """
    permisos_antes = stat.S_IMODE(ruta.stat().st_mode)
    ruta.chmod(permisos)
    try:
        try:
            intentar()
        except PermissionError:
            pass
        else:
            pytest.skip("el permiso no se pierde: hace falta un usuario normal")
        yield
    finally:
        ruta.chmod(permisos_antes)


def sin_permiso_de_lectura():
    """La API no puede leer ni escribir el fichero de datos."""
    return sin_permiso(storage.RUTA_DB, 0o000, storage.RUTA_DB.read_bytes)


def sin_permiso_de_escritura():
    """La API puede leer el fichero de datos, pero no escribirlo."""
    return sin_permiso(
        storage.RUTA_DB, 0o444, lambda: storage.RUTA_DB.open("r+b").close()
    )


def sin_permiso_en_la_carpeta():
    """La API no puede crear ficheros en la carpeta del fichero de datos."""
    carpeta = storage.RUTA_DB.parent

    def crear_un_fichero():
        prueba = carpeta / "prueba"
        prueba.touch()
        prueba.unlink()

    return sin_permiso(carpeta, 0o555, crear_un_fichero)


def interrumpir_api(accion, byte):
    """Ejecuta la API en otro proceso, que muere si escribe más allá de ese byte.

    `accion` es una de las de `tests/api_interrumpida.py`. Devuelve si el proceso ha
    muerto así. Si no ha llegado a ese byte, tiene que haber terminado bien. Omite el
    test si el sistema no tiene ese límite (Windows).
    """
    pytest.importorskip("resource")
    import signal

    # `-B`: sin escribir ficheros `.pyc`, a los que también afectaría el límite. La
    # salida va a una tubería por lo mismo.
    proceso = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "tests.api_interrumpida",
            str(storage.RUTA_DB),
            accion,
            str(byte),
        ],
        cwd=Path(__file__).parent.parent,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=60,
    )
    assert proceso.returncode in (0, -signal.SIGXFSZ), proceso.stdout
    interrumpido = proceso.returncode != 0
    if interrumpido:
        # Prueba de que estaba escribiendo la base de datos, y no otro fichero.
        assert otros_ficheros(), "no queda ningún fichero temporal ni `-journal`"
    # Ninguna escritura de SQLite cabe en 50 bytes.
    assert interrumpido or byte > 50, "el proceso no se ha interrumpido"
    return interrumpido


def otros_ficheros():
    """Nombres de lo que hay en la carpeta del fichero de datos, además de él."""
    return sorted(
        ruta.name for ruta in storage.RUTA_DB.parent.iterdir() if ruta != storage.RUTA_DB
    )


# --- las doce peticiones (sección 7) ---

DOCE_PETICIONES = {
    "listar-empleados": lambda cliente: cliente.get("/empleados"),
    "consultar-empleado": lambda cliente: cliente.get("/empleados/1"),
    "alta": lambda cliente: cliente.post("/empleados", json=ALTA_EVA),
    "actualizar-empleado": lambda cliente: enviar_actualizacion(
        cliente, 1, datos_actualizacion(ANA, cargo="manager")
    ),
    "baja": lambda cliente: cliente.delete("/empleados/1"),
    "listar-contratos": lambda cliente: cliente.get("/empleados/1/contratos"),
    "registrar-contrato": lambda cliente: enviar_contrato(
        cliente, 1, datos_contrato(TEMPORAL_ANA)
    ),
    "contratos-por-fin": lambda cliente: cliente.get(
        "/contratos", params={"fin_desde": "2026-01-01", "fin_hasta": "2026-12-31"}
    ),
    "solapados": lambda cliente: cliente.get("/contratos/solapados"),
    "consultar-contrato": lambda cliente: cliente.get("/contratos/1"),
    "corregir-contrato": lambda cliente: enviar_correccion(
        cliente, 1, datos_contrato(TEMPORAL_ANA, salario_anual=26000)
    ),
    "anular-contrato": lambda cliente: cliente.delete("/contratos/1"),
}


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


def comprobar_no_arranca(excepcion, mensaje):
    """Comprueba que el arranque falla con ese error, cuyo mensaje acaba con la ruta."""
    with pytest.raises(excepcion) as error:
        with TestClient(app):
            pass
    assert str(error.value) == f"{mensaje}: {storage.RUTA_DB}"


def comprobar_fichero_danado():
    """RN-38: la API no arranca, avisa de que el fichero está dañado y no lo toca."""
    contenido_antes = storage.RUTA_DB.read_bytes()

    comprobar_no_arranca(ValueError, "Fichero de datos dañado")

    assert storage.RUTA_DB.read_bytes() == contenido_antes


def comprobar_500(respuesta):
    """Comprueba el 500 que da FastAPI por defecto (P-11)."""
    assert respuesta.status_code == 500, respuesta.text
    assert respuesta.text == "Internal Server Error"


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
