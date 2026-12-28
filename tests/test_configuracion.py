"""Configuración de la conexión y protección de los tests, en otro proceso (sprint 7).

Las direcciones son inventadas, salvo en CA-335, que usa la de los tests.
"""

import os
import re

import pytest

from tests.utilidades import FALTA_LA_VARIABLE, PROYECTO, ejecutar_python

# En el puerto 1 no escucha nadie.
URL_DEL_ENV = "postgresql://usuario:clave-inventada@127.0.0.1:1/del_env"
URL_DEL_SISTEMA = "postgresql://usuario:clave-inventada@127.0.0.1:1/del_sistema"

# Compara la dirección sin escribirla: por error, podría ser la de verdad.
COMPARAR_URL = """
import sys
from app import storage

if storage.URL_DB != sys.argv[1]:
    sys.exit("storage.URL_DB no es la dirección esperada")
"""

# Antes de arrancar comprueba que no hay ninguna dirección, y no deja conectar: si el
# código leyera por error el `.env` del proyecto, usaría la base de datos de verdad.
ARRANCAR_SIN_DIRECCION = """
import sys
import psycopg


def no_conectar(*argumentos, **opciones):
    raise RuntimeError("la API ha intentado conectar")


psycopg.connect = psycopg.Connection.connect = no_conectar

from fastapi.testclient import TestClient
from app import storage
from app.main import app

if storage.URL_DB.strip():
    sys.exit("storage.URL_DB tiene una dirección")
try:
    with TestClient(app):
        pass
except ValueError as error:
    if str(error) != sys.argv[1]:
        sys.exit("el mensaje del error no es el esperado")
else:
    sys.exit("la API ha arrancado")
"""

TEST_CA333 = "tests/test_base_de_datos.py::test_ca333_la_suite_usa_la_base_de_los_tests"


@pytest.fixture
def directorio_vacio():
    """Sustituye a la de `conftest.py`: estos tests no usan la base de datos."""


def escribir_env(carpeta):
    """Crea en la carpeta un `.env` con una dirección inventada."""
    (carpeta / ".env").write_text(f"DATABASE_URL={URL_DEL_ENV}\n", encoding="utf-8")


def ejecutar_pytest(carpeta, **variables):
    """Ejecuta pytest en otro proceso, desde esa carpeta, solo con el test de CA-333.

    Con la suite entera, un fallo de la protección la ejecutaría dentro de sí misma.
    """
    return ejecutar_python(
        *("-m", "pytest", "-p", "no:cacheprovider", str(PROYECTO / TEST_CA333)),
        carpeta=carpeta,
        **variables,
    )


# --- de dónde se lee la dirección ---


def test_ca316_direccion_de_env(tmp_path):
    escribir_env(tmp_path)

    proceso = ejecutar_python("-c", COMPARAR_URL, URL_DEL_ENV, carpeta=tmp_path)

    assert proceso.returncode == 0, proceso.stdout


def test_ca317_la_direccion_del_sistema_manda_sobre_env(tmp_path):
    escribir_env(tmp_path)

    proceso = ejecutar_python(
        *("-c", COMPARAR_URL, URL_DEL_SISTEMA),
        carpeta=tmp_path,
        DATABASE_URL=URL_DEL_SISTEMA,
    )

    assert proceso.returncode == 0, proceso.stdout


@pytest.mark.parametrize(
    "valor", [pytest.param("", id="vacia"), pytest.param("   ", id="tres-espacios")]
)
def test_ca318_direccion_vacia_en_el_sistema_impide_arrancar(tmp_path, valor):
    escribir_env(tmp_path)

    proceso = ejecutar_python(
        *("-c", ARRANCAR_SIN_DIRECCION, FALTA_LA_VARIABLE),
        carpeta=tmp_path,
        DATABASE_URL=valor,
    )

    assert proceso.returncode == 0, proceso.stdout


@pytest.mark.parametrize(
    "env_en_la_carpeta_de_encima",
    [pytest.param(False, id="sin-env"), pytest.param(True, id="env-en-otra-carpeta")],
)
def test_ca319_sin_direccion_no_arranca(tmp_path, env_en_la_carpeta_de_encima):
    trabajo = tmp_path / "trabajo"
    trabajo.mkdir()
    if env_en_la_carpeta_de_encima:
        escribir_env(tmp_path)

    proceso = ejecutar_python(
        "-c", ARRANCAR_SIN_DIRECCION, FALTA_LA_VARIABLE, carpeta=trabajo
    )

    assert proceso.returncode == 0, proceso.stdout


# --- protección de la base de datos de los tests ---

URL_DIRECTORIO_TEST = "postgresql://usuario:clave-inventada@127.0.0.1/directorio_test"


@pytest.mark.parametrize(
    "variables",
    [
        pytest.param(None, id="falta"),
        pytest.param({"TEST_DATABASE_URL": ""}, id="vacia"),
        pytest.param(
            {
                "TEST_DATABASE_URL": (
                    "postgresql://usuario:clave-inventada@127.0.0.1:5432/empleados"
                )
            },
            id="no-acaba-en-test",
        ),
        pytest.param(
            {
                "TEST_DATABASE_URL": URL_DIRECTORIO_TEST,
                "DATABASE_URL": (
                    "postgresql://otro:otra-clave@localhost:5432/directorio_test"
                ),
            },
            id="misma-base-en-localhost",
        ),
        pytest.param(
            {
                "TEST_DATABASE_URL": URL_DIRECTORIO_TEST,
                "DATABASE_URL": "postgresql://otro:otra-clave@[::1]:5432/directorio_test",
            },
            id="misma-base-en-ipv6",
        ),
    ],
)
def test_ca332_direccion_no_segura_para_la_suite(tmp_path, variables):
    carpeta = tmp_path if variables is None else PROYECTO

    proceso = ejecutar_pytest(carpeta, **(variables or {}))

    assert proceso.returncode != 0
    assert "TEST_DATABASE_URL" in proceso.stdout
    assert re.search(r"\d+ (passed|failed|error|skipped)", proceso.stdout) is None
    assert "clave-inventada" not in proceso.stdout
    assert "otra-clave" not in proceso.stdout


def test_ca335_la_suite_no_necesita_database_url(tmp_path):
    proceso = ejecutar_pytest(
        tmp_path, TEST_DATABASE_URL=os.environ["TEST_DATABASE_URL"]
    )

    assert proceso.returncode == 0, proceso.stdout
    assert "1 passed" in proceso.stdout
