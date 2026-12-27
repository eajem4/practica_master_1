"""Endpoints del directorio de empleados."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app import storage
from app.models import (
    Empleado,
    EmpleadoActualizar,
    EmpleadoCrear,
    FiltrosEmpleados,
)

router: APIRouter = APIRouter(prefix="/empleados", tags=["empleados"])

# Los endpoints son `async def` sin `await` a propósito. Así se ejecutan
# enteros en el bucle de eventos, sin que otra petición se intercale entre
# comprobar el email, asignar el id y guardar. Con `def`, FastAPI los
# ejecutaría en hilos y dos altas simultáneas podrían solaparse.


@router.post(
    "", response_model=Empleado, status_code=status.HTTP_201_CREATED
)
async def crear_empleado(datos: EmpleadoCrear) -> Empleado:
    """Da de alta a un empleado, que queda activo.

    Args:
        datos: Nombre, email y cargo del empleado.

    Returns:
        El empleado creado, con el id que le asigna el sistema.

    Raises:
        HTTPException: 409 si ya hay un empleado con ese email.
    """
    if storage.existe_email(datos.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un empleado con ese email",
        )
    return storage.crear_empleado(datos)


@router.get(
    "", response_model=list[Empleado], status_code=status.HTTP_200_OK
)
async def listar_empleados(
    filtros: Annotated[FiltrosEmpleados, Query()],
) -> list[Empleado]:
    """Lista los empleados, activos y de baja, ordenados por id.

    Con filtros, solo aparecen los empleados que los cumplen todos. Si
    ninguno los cumple, la lista está vacía.

    Args:
        filtros: Filtros opcionales por cargo y por estado.

    Returns:
        Los empleados encontrados, de menor a mayor id.
    """
    return storage.listar_empleados(filtros.cargo, filtros.activo)


@router.get(
    "/{id}", response_model=Empleado, status_code=status.HTTP_200_OK
)
async def consultar_empleado(
    id: Annotated[int, Path(description="Id del empleado")],
) -> Empleado:
    """Devuelve un empleado, esté activo o de baja.

    Args:
        id: Id del empleado.

    Returns:
        El empleado con ese id.

    Raises:
        HTTPException: 404 si no hay ningún empleado con ese id.
    """
    empleado = storage.obtener_empleado(id)
    if empleado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empleado no encontrado",
        )
    return empleado


@router.put(
    "/{id}", response_model=Empleado, status_code=status.HTTP_200_OK
)
async def actualizar_empleado(id: int, datos: EmpleadoActualizar):
    if storage.obtener_empleado(id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empleado no encontrado",
        )
    if storage.existe_email(datos.email, id_excluido=id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un empleado con ese email",
        )
    return storage.actualizar_empleado(id, datos)


@router.delete(
    "/{id}", response_model=Empleado, status_code=status.HTTP_200_OK
)
async def dar_de_baja(id: int):
    if storage.obtener_empleado(id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empleado no encontrado",
        )
    return storage.dar_de_baja(id)
