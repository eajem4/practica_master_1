"""Punto de entrada de la API de directorio de empleados."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import storage
from app.routers import empleados


@asynccontextmanager
async def arrancar(app: FastAPI) -> AsyncIterator[None]:
    """Carga los datos guardados antes de atender peticiones.

    Args:
        app: Aplicación que arranca; la pasa FastAPI y no se usa.

    Raises:
        ValueError: Si el fichero de datos está dañado; la API no arranca.
    """
    storage.cargar()
    yield


app: FastAPI = FastAPI(title="Directorio de empleados", lifespan=arrancar)
app.include_router(empleados.router)
