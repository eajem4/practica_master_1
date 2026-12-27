import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import escribir_empleados


@pytest.fixture(autouse=True)
def directorio_vacio(tmp_path, monkeypatch):
    """Cada test usa un fichero temporal sin empleados: nunca db/empleados.json."""
    monkeypatch.setattr(storage, "RUTA_DB", tmp_path / "empleados.json")
    escribir_empleados()
    storage.reset()
    yield
    storage.reset()


@pytest.fixture
def cliente(directorio_vacio):
    """API arrancada con el directorio vacío."""
    with TestClient(app) as cliente_api:
        yield cliente_api
