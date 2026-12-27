from fastapi import APIRouter, HTTPException

from app import storage
from app.models import Empleado, EmpleadoCrear

router = APIRouter(prefix="/empleados", tags=["empleados"])


@router.post("", response_model=Empleado, status_code=201)
async def crear_empleado(datos: EmpleadoCrear):
    if storage.existe_email(datos.email):
        raise HTTPException(409, "Ya existe un empleado con ese email")
    return storage.crear_empleado(datos)


@router.get("/{id}", response_model=Empleado, status_code=200)
async def consultar_empleado(id: int):
    empleado = storage.obtener_empleado(id)
    if empleado is None:
        raise HTTPException(404, "Empleado no encontrado")
    return empleado
