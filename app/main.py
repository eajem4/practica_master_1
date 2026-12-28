"""Punto de entrada de la API de directorio de empleados."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import storage
from app.routers import contratos, empleados


@asynccontextmanager
async def arrancar(app: FastAPI) -> AsyncIterator[None]:
    """Crea las tablas o comprueba los datos antes de atender peticiones.

    Args:
        app: Aplicación que arranca; la pasa FastAPI y no se usa.

    Raises:
        OSError: Si no se puede conectar con la base de datos, crear las
            tablas o leerlas; la API no arranca.
        ValueError: Si falta `DATABASE_URL` o la base de datos está dañada;
            la API no arranca.
    """
    # Si hay alguna tabla, no se llama a `crear_tablas`: añadiría la que
    # falte a una base de datos dañada, que no se debe modificar (RN-42).
    if storage.hay_tablas():
        storage.comprobar_base()
    else:
        storage.crear_tablas()
    yield


app: FastAPI = FastAPI(title="Directorio de empleados", lifespan=arrancar)
app.include_router(empleados.router)
app.include_router(contratos.router)
app.include_router(contratos.router_contratos)


@app.exception_handler(RequestValidationError)
async def responder_datos_no_validos(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    """Responde 422 a una petición con datos no válidos.

    El 422 estándar de FastAPI repite los datos recibidos, y algunos no se
    pueden enviar en JSON, como `NaN` o un texto no codificable en UTF-8.
    En ese caso se responde con la forma reducida (P-15).

    Args:
        request: Petición rechazada.
        error: Errores de validación de la petición.

    Returns:
        El 422 estándar o, si no se puede crear, otro cuyos errores solo
        tienen `loc`, `msg` y `type`.
    """
    try:
        return await request_validation_exception_handler(request, error)
    # `Exception` a propósito: la forma reducida vale para cualquier motivo
    # (P-15), también `RecursionError` por exceso de niveles (P-17). Se
    # decide al crear la respuesta porque una comprobación previa podría
    # no prever todos los casos.
    except Exception:
        reducidos = [
            {campo: detalle[campo] for campo in ("loc", "msg", "type")}
            for detalle in error.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": reducidos},
        )
