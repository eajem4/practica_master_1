import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import (
    ANA,
    CUATRO_CONTRATOS,
    LUIS,
    MARTA,
    api_con_contratos,
    escribir_empleados,
)


@pytest.fixture(autouse=True)
def directorio_vacio(tmp_path, monkeypatch):
    """Cada test usa un fichero temporal sin empleados: nunca db/empleados.db."""
    monkeypatch.setattr(storage, "RUTA_DB", tmp_path / "empleados.db")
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
