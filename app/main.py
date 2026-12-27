from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import storage
from app.routers import empleados


@asynccontextmanager
async def arrancar(app):
    storage.cargar()
    yield


app = FastAPI(title="Directorio de empleados", lifespan=arrancar)
app.include_router(empleados.router)
