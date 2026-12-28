"""Datos de ejemplo (sección 7 de la spec) y funciones auxiliares de los tests."""

import json
import os
import socket
import subprocess
import sys
import threading
import time
from contextlib import closing, contextmanager
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlencode

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict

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

# Columnas de las dos tablas de la base de datos y su tipo de PostgreSQL (sección 4).
COLUMNAS = {
    "empleados": {
        "id": "bigint",
        "nombre": "text",
        "email": "text",
        "cargo": "text",
        "activo": "boolean",
    },
    "contratos": {
        "id_contrato": "bigint",
        "id_empleado": "bigint",
        "fecha_inicio": "date",
        "fecha_fin": "date",
        "salario_anual": "double precision",
        "tipo": "text",
        "anulado": "boolean",
    },
}

# Avisos de arranque (P-59). A los tres últimos les sigue el nombre de la base de datos.
FALTA_LA_VARIABLE = "Falta la variable DATABASE_URL o está vacía"
NO_SE_PUEDE_CONECTAR = (
    "No se puede conectar con la base de datos: "
    "revisa DATABASE_URL y que PostgreSQL esté en marcha"
)
NO_SE_PUEDE_CREAR = "No se pueden crear las tablas en la base de datos"
NO_SE_PUEDE_LEER = "No se puede leer la base de datos"
DANADA = "Base de datos dañada"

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
    """API arrancada con Ana, Luis y Marta, y con esos contratos guardados.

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


# --- base de datos de los tests ---


def conectar():
    """Conexión del test con la base de datos de `TEST_DATABASE_URL`, nunca con otra.

    Con `with`, guarda los cambios y se cierra al salir. No usa `storage.URL_DB`, que
    algunos tests cambian. El error no repite la dirección, que lleva la contraseña.
    """
    try:
        conexion = psycopg.connect(os.environ["TEST_DATABASE_URL"], connect_timeout=5)
    except psycopg.Error:
        raise RuntimeError(
            "No se puede conectar con la base de datos de TEST_DATABASE_URL"
        ) from None
    if not conexion.info.dbname.endswith("_test"):
        conexion.close()
        raise RuntimeError("El nombre de la base de datos de los tests no acaba en _test")
    # Si algo se queda bloqueado, el test falla en lugar de no terminar nunca.
    conexion.execute("SET lock_timeout = '10s'")
    conexion.commit()
    return conexion


def nombre_de_la_base():
    """Nombre de la base de datos de los tests, el `<nombre>` de la spec."""
    with conectar() as conexion:
        return conexion.info.dbname


def borrar_tablas():
    """Deja la base de datos sin ninguna de las dos tablas.

    Borra también lo que haya dejado un test interrumpido: el tipo de CA-284 y la función
    de los disparadores.
    """
    with conectar() as conexion:
        conexion.execute("DROP TABLE IF EXISTS contratos, empleados CASCADE")
        conexion.execute("DROP TYPE IF EXISTS contratos CASCADE")
        conexion.execute("DROP FUNCTION IF EXISTS impedir_guardado CASCADE")


def crear_tablas_sin_restricciones():
    """Crea las "tablas sin restricciones" de la sección 7."""
    with conectar() as conexion:
        for tabla, columnas in COLUMNAS.items():
            definicion = ", ".join(f"{nombre} {tipo}" for nombre, tipo in columnas.items())
            conexion.execute(f"CREATE TABLE {tabla} ({definicion})")


def escribir_empleados(*empleados, sin_restricciones=False):
    """Deja en la base de datos esos empleados y ningún contrato."""
    escribir_datos(empleados, [], sin_restricciones)


def escribir_datos(empleados, contratos, sin_restricciones=False):
    """Crea otra vez las dos tablas, con esas filas insertadas en ese orden.

    Un dato que falta se guarda como `NULL`, salvo `anulado`, que se guarda como falso.
    Usa las tablas de `storage.crear_tablas()`, salvo si se piden sin restricciones.
    """
    borrar_tablas()
    if sin_restricciones:
        crear_tablas_sin_restricciones()
    else:
        storage.crear_tablas()
    with conectar() as conexion:
        insertar(conexion, "empleados", empleados)
        insertar(
            conexion, "contratos", [{"anulado": False} | contrato for contrato in contratos]
        )


def insertar(conexion, tabla, filas):
    """Inserta esas filas en la tabla, en ese orden."""
    columnas = COLUMNAS[tabla]
    marcas = ", ".join("%s" for _ in columnas)
    with conexion.cursor() as cursor:
        cursor.executemany(
            f"INSERT INTO {tabla} ({', '.join(columnas)}) VALUES ({marcas})",
            [[fila.get(columna) for columna in columnas] for fila in filas],
        )


def cambiar_base(sentencia):
    """Ejecuta esa sentencia SQL, como haría otro programa (sección 7)."""
    with conectar() as conexion:
        conexion.execute(sentencia)


def leer_datos():
    """Filas de las dos tablas, escritas como en las respuestas (sección 7).

    Cada tabla se lee en el orden de su id. `anulado` solo aparece si es verdadero.
    """
    datos = {}
    with conectar() as conexion:
        for tabla, columnas in COLUMNAS.items():
            clave = next(iter(columnas))
            filas = conexion.execute(
                f"SELECT {', '.join(columnas)} FROM {tabla} ORDER BY {clave}"
            )
            datos[tabla] = [
                como_respuesta(dict(zip(columnas, fila, strict=True))) for fila in filas
            ]
    return datos


def como_respuesta(fila):
    """Esa fila, con las fechas y la marca de anulado como en las respuestas."""
    fila = {
        columna: valor.isoformat() if isinstance(valor, date) else valor
        for columna, valor in fila.items()
    }
    return sin_campo(fila, "anulado") if fila.get("anulado") is False else fila


def leer_columnas():
    """Tablas que hay, cada una con el nombre, el tipo y si admite `NULL` cada columna."""
    tablas = {}
    with conectar() as conexion:
        for tabla, *columna in conexion.execute(
            "SELECT table_name, column_name, data_type, is_nullable "
            "FROM information_schema.columns WHERE table_schema = current_schema() "
            "ORDER BY table_name, ordinal_position"
        ):
            tablas.setdefault(tabla, []).append(tuple(columna))
    return tablas


def leer_contenido():
    """Contenido entero de la base de datos, para ver si es idéntico al de antes.

    Las filas se leen como texto porque Python no puede representar la fecha `infinity`.
    """
    columnas = leer_columnas()
    with conectar() as conexion:
        filas = {
            tabla: conexion.execute(
                f"SELECT t::text FROM {tabla} AS t ORDER BY 1"
            ).fetchall()
            for tabla in columnas
        }
    return columnas, filas


@contextmanager
def guardado_que_falla(accion="RAISE EXCEPTION 'disco lleno' USING ERRCODE = '53100'"):
    """Un disparador impide guardar cuando la fila ya se ha escrito (sección 7).

    `accion` es lo que ejecuta. El disparador se quita al salir.
    """
    with conectar() as conexion:
        conexion.execute(
            "CREATE FUNCTION impedir_guardado() RETURNS trigger LANGUAGE plpgsql "
            f"AS $$ BEGIN {accion}; RETURN NULL; END $$"
        )
        for tabla in COLUMNAS:
            conexion.execute(
                f"CREATE TRIGGER impedir_guardado AFTER INSERT OR UPDATE ON {tabla} "
                "FOR EACH ROW EXECUTE FUNCTION impedir_guardado()"
            )
    try:
        yield
    finally:
        cambiar_base("DROP FUNCTION impedir_guardado CASCADE")


def conexion_que_se_corta():
    """La conexión se corta durante el guardado (sección 7).

    La espera hace que el corte llegue antes de que termine el guardado.
    """
    return guardado_que_falla(
        "PERFORM pg_terminate_backend(pg_backend_pid()); PERFORM pg_sleep(2)"
    )


@contextmanager
def tablas_bloqueadas(modo="ACCESS EXCLUSIVE", segundos=None):
    """Otra conexión bloquea las dos tablas (sección 7).

    `ACCESS EXCLUSIVE` no deja ni leerlas; `EXCLUSIVE`, solo impide escribir. El bloqueo
    termina al salir o, si se indican, cuando pasan esos segundos, desde otro hilo. Nunca
    dura más de 20: una API que esperase sin límite haría fallar el test, no pararlo.
    """
    with closing(conectar()) as conexion:
        conexion.execute(f"LOCK TABLE empleados, contratos IN {modo} MODE")
        temporizador = threading.Timer(segundos or 20, conexion.rollback)
        temporizador.start()
        try:
            yield
        finally:
            if segundos is None:
                temporizador.cancel()
            temporizador.join()


# --- direcciones y servidores ---


def url_de_los_tests(opciones=None, **cambios):
    """La dirección de los tests, con esos cambios (`host`, `port`, `password`, `dbname`).

    `opciones` se añade al parámetro `options`, codificado como pide una dirección.
    """
    datos = conninfo_to_dict(os.environ["TEST_DATABASE_URL"]) | cambios
    if opciones is not None:
        datos["options"] = f"{datos.get('options', '')} {opciones}".strip()
    usuario = quote(str(datos.pop("user", "")), safe="")
    if "password" in datos:
        usuario += ":" + quote(str(datos.pop("password")), safe="")
    servidor = str(datos.pop("host", ""))
    if servidor.startswith("/"):
        datos["host"], servidor = servidor, ""
    elif ":" in servidor:
        servidor = f"[{servidor}]"
    if servidor and "port" in datos:
        servidor += f":{datos.pop('port')}"
    base = quote(str(datos.pop("dbname", "")), safe="")
    parametros = f"?{urlencode(datos, quote_via=quote)}" if datos else ""
    return f"postgresql://{usuario}@{servidor}/{base}{parametros}"


def url_de_solo_lectura():
    """La dirección de los tests, con la base de datos de solo lectura (sección 7)."""
    return url_de_los_tests(opciones="-c default_transaction_read_only=on")


def url_con_otra_clave(clave):
    """La dirección de los tests, con esa contraseña, que PostgreSQL tiene que rechazar.

    Omite el test si la acepta, porque el servidor no pide contraseña (`trust`).
    """
    url = url_de_los_tests(password=clave)
    try:
        psycopg.connect(url, connect_timeout=5).close()
    except psycopg.OperationalError:
        return url
    pytest.skip("PostgreSQL acepta cualquier contraseña: no se puede probar que la rechace")


@contextmanager
def postgresql_parado():
    """`storage.URL_DB` apunta a un puerto en el que no escucha nadie (P-63).

    El puerto queda reservado sin escuchar, para que no lo ocupe otro programa. Al salir,
    "PostgreSQL vuelve".
    """
    with socket.socket() as reservado, pytest.MonkeyPatch.context() as parche:
        reservado.bind(("127.0.0.1", 0))
        puerto = reservado.getsockname()[1]
        parche.setattr(storage, "URL_DB", url_de_los_tests(host="127.0.0.1", port=puerto))
        yield


@contextmanager
def servidores_mudos(cuantos):
    """Puertos de `127.0.0.1` que aceptan la conexión, pero no contestan nunca.

    A los 15 segundos se cierran: una API que esperase sin límite haría fallar el test,
    no pararlo.
    """
    servidores = [socket.create_server(("127.0.0.1", 0)) for _ in range(cuantos)]

    def cerrar():
        for servidor in servidores:
            servidor.close()

    temporizador = threading.Timer(15, cerrar)
    temporizador.start()
    try:
        yield [servidor.getsockname()[1] for servidor in servidores]
    finally:
        temporizador.cancel()
        temporizador.join()
        cerrar()


@contextmanager
def comprobar_duracion(minimo, maximo):
    """Comprueba que lo que hay dentro tarda entre esos segundos."""
    inicio = time.monotonic()
    yield
    duracion = time.monotonic() - inicio
    assert minimo <= duracion < maximo, f"ha tardado {duracion:.1f} segundos"


# --- otro proceso ---

PROYECTO = Path(__file__).parent.parent


def ejecutar_python(*argumentos, carpeta, **variables):
    """Ejecuta Python en otro proceso, desde esa carpeta y con esas variables.

    No hereda ni `DATABASE_URL` ni `TEST_DATABASE_URL`: si no se indican, no están.
    """
    entorno = {
        nombre: valor
        for nombre, valor in os.environ.items()
        if nombre not in ("DATABASE_URL", "TEST_DATABASE_URL")
    }
    return subprocess.run(
        [sys.executable, "-B", *argumentos],
        cwd=carpeta,
        env=entorno | {"PYTHONPATH": str(PROYECTO)} | variables,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        timeout=60,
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
    """Sección 7: la consulta devuelve al mismo empleado y la base de datos es idéntica."""
    comprobar_empleado(cliente.get(f"/empleados/{empleado['id']}"), empleado)
    assert leer_contenido() == contenido_antes


def comprobar_no_guarda_nada(cliente, id_siguiente, contenido_antes):
    """RN-06: el id que tocaba no existe y la base de datos queda como estaba."""
    comprobar_no_encontrado(cliente, id_siguiente)
    assert leer_contenido() == contenido_antes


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
    """Comprueba que el arranque falla con ese error y ese mensaje, y devuelve el error."""
    with pytest.raises(excepcion) as error:
        with TestClient(app):
            pass
    assert str(error.value) == mensaje
    return error.value


def comprobar_base_danada():
    """RN-43: la API no arranca, avisa de que la base de datos está dañada y no la toca."""
    contenido_antes = leer_contenido()

    comprobar_no_arranca(ValueError, f"{DANADA}: {nombre_de_la_base()}")

    assert leer_contenido() == contenido_antes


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
    """Sección 7: la consulta devuelve el mismo contrato y la base de datos es idéntica."""
    comprobar_contrato(cliente.get(f"/contratos/{contrato['id_contrato']}"), contrato)
    assert leer_contenido() == contenido_antes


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
