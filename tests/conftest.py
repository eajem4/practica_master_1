import os

import psycopg
import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict

# --- protección de la base de datos (RN-48) ---


def leer_direccion(url):
    """Servidores, cada uno con su puerto, y nombre de la base de datos de esa dirección.

    `localhost`, `127.0.0.1` y `::1` son el mismo servidor, y el puerto es 5432 si falta
    (P-62). Una dirección vacía o mal escrita no tiene ni servidores ni nombre.
    """
    try:
        datos = conninfo_to_dict(url)
    except psycopg.Error:
        datos = {}
    if not datos:
        return set(), ""
    servidores = str(datos.get("host", "localhost")).lower().split(",")
    puertos = str(datos.get("port", "5432")).split(",")
    if len(puertos) == 1:
        puertos *= len(servidores)
    iguales = ("", "127.0.0.1", "::1")
    pares = {
        ("localhost" if servidor in iguales else servidor, puerto or "5432")
        for servidor, puerto in zip(servidores, puertos, strict=False)
    }
    return pares, str(datos.get("dbname", datos.get("user", "")))


def motivo_para_parar(url_tests, url_api):
    """Por qué no es seguro usar esa dirección en los tests, o `None` si lo es."""
    if not url_tests.strip():
        return "falta la variable TEST_DATABASE_URL o está vacía"
    servidores, nombre = leer_direccion(url_tests)
    if not nombre.endswith("_test"):
        return "el nombre de la base de datos de TEST_DATABASE_URL no acaba en _test"
    servidores_api, nombre_api = leer_direccion(url_api)
    if nombre == nombre_api and servidores & servidores_api:
        return "TEST_DATABASE_URL y DATABASE_URL apuntan a la misma base de datos"
    return None


load_dotenv(".env")
URL_TESTS = os.environ.get("TEST_DATABASE_URL", "")
motivo = motivo_para_parar(URL_TESTS, os.environ.get("DATABASE_URL", ""))
if motivo is not None:
    # El aviso no muestra ninguna dirección, porque llevan la contraseña.
    pytest.exit(f"No se ejecuta ningún test: {motivo}.", returncode=1)

# Desde aquí, la dirección de verdad ya no existe para la API: `storage.URL_DB` toma esta
# al importarse. Por eso `app` se importa después.
os.environ["DATABASE_URL"] = URL_TESTS

from app import storage  # noqa: E402
from app.main import app  # noqa: E402
from tests.utilidades import (  # noqa: E402
    ANA,
    CUATRO_CONTRATOS,
    LUIS,
    MARTA,
    api_con_contratos,
    conectar,
    escribir_empleados,
)


def pytest_configure(config):
    """Acorta las trazas: las largas muestran los argumentos, también la dirección."""
    if config.option.tbstyle in ("auto", "long"):
        config.option.tbstyle = "short"


@pytest.fixture(scope="session")
def servidor_en_marcha():
    """Para la suite si no se puede usar la base de datos de los tests."""
    try:
        conectar().close()
    except RuntimeError as error:
        pytest.exit(str(error), returncode=1)


# --- API y datos de cada test ---


@pytest.fixture(autouse=True)
def directorio_vacio(monkeypatch, servidor_en_marcha):
    """Cada test empieza con las tablas vacías de la base de datos de los tests.

    Se preparan al empezar, no al terminar: así, un test interrumpido no estropea el
    siguiente.
    """
    monkeypatch.setattr(storage, "URL_DB", URL_TESTS)
    escribir_empleados()


@pytest.fixture
def cliente(directorio_vacio):
    """API arrancada con el directorio vacío."""
    with TestClient(app) as cliente_api:
        yield cliente_api


@pytest.fixture
def cliente_con_500(directorio_vacio):
    """Como `cliente`, pero un fallo de la API se recibe como un 500, no como excepción."""
    with TestClient(app, raise_server_exceptions=False) as cliente_api:
        yield cliente_api


@pytest.fixture
def cliente_con_guardados(directorio_vacio):
    """API arrancada con Ana, Luis y Marta guardados; un fallo se recibe como un 500."""
    escribir_empleados(ANA, LUIS, MARTA)
    with TestClient(app, raise_server_exceptions=False) as cliente_api:
        yield cliente_api


@pytest.fixture
def cliente_con_contratos(directorio_vacio):
    """API arrancada con los cuatro contratos de ejemplo; un fallo se recibe como un 500."""
    with api_con_contratos(*CUATRO_CONTRATOS) as cliente_api:
        yield cliente_api


@pytest.fixture
def cliente_sin_restricciones(directorio_vacio):
    """Como `cliente_con_contratos`, pero con tablas que admiten datos no válidos."""
    with api_con_contratos(*CUATRO_CONTRATOS, sin_restricciones=True) as cliente_api:
        yield cliente_api
