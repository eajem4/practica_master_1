"""Punto de entrada de la API de directorio de empleados."""

import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.encoders import jsonable_encoder
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import storage
from app.models import es_codificable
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


@app.exception_handler(RequestValidationError)
async def responder_datos_no_validos(request, error):
    errores = jsonable_encoder(error.errors())
    if es_codificable(json.dumps(errores, ensure_ascii=False)):
        return await request_validation_exception_handler(request, error)
    reducidos = [
        {campo: detalle[campo] for campo in ("loc", "msg", "type")}
        for detalle in errores
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": reducidos},
    )
