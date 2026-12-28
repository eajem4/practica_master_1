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

IdEmpleado = Annotated[int, Path(description="Id del empleado")]


def buscar_empleado(id_empleado: int) -> Empleado:
    """Busca un empleado y responde con un error si no existe.

    Args:
        id_empleado: Id del empleado.

    Returns:
        El empleado con ese id, activo o de baja.

    Raises:
        HTTPException: 404 si no hay ningún empleado con ese id.
    """
    empleado = storage.obtener_empleado(id_empleado)
    if empleado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empleado no encontrado",
        )
    return empleado


def comprobar_email_libre(email: str, id_excluido: int | None = None) -> None:
    """Responde con un error si otro empleado ya tiene ese email.

    Args:
        email: Email que se quiere guardar.
        id_excluido: Id del empleado que se actualiza, o `None` en un alta.

    Raises:
        HTTPException: 409 si ya hay un empleado con ese email, sin contar
            el excluido.
    """
    if storage.existe_email(email, id_excluido):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un empleado con ese email",
        )


# Los endpoints son `async def` sin `await` a propósito. Así se ejecutan
# enteros en el bucle de eventos, sin que otra petición se intercale entre
# comprobar el email, asignar el id y guardar. Con `def`, FastAPI los
# ejecutaría en hilos y dos peticiones simultáneas podrían solaparse.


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
    comprobar_email_libre(datos.email)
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
        filtros: Filtros opcionales por cargo, por estado y por nombre.

    Returns:
        Los empleados encontrados, de menor a mayor id.
    """
    return storage.listar_empleados(
        filtros.cargo, filtros.activo, filtros.nombre
    )


@router.get(
    "/{id}", response_model=Empleado, status_code=status.HTTP_200_OK
)
async def consultar_empleado(id: IdEmpleado) -> Empleado:
    """Devuelve un empleado, esté activo o de baja.

    Args:
        id: Id del empleado.

    Returns:
        El empleado con ese id.

    Raises:
        HTTPException: 404 si no hay ningún empleado con ese id.
    """
    return buscar_empleado(id)


@router.put(
    "/{id}", response_model=Empleado, status_code=status.HTTP_200_OK
)
async def actualizar_empleado(
    id: IdEmpleado, datos: EmpleadoActualizar
) -> Empleado:
    """Sustituye los datos de un empleado, salvo el id, que nunca cambia.

    Con `activo` se puede dar de baja a un empleado o volver a activarlo.

    Args:
        id: Id del empleado.
        datos: Nombre, email, cargo y estado del empleado; se envían todos,
            aunque no cambien.

    Returns:
        El empleado con los datos nuevos, tal como se guardan.

    Raises:
        HTTPException: 404 si no hay ningún empleado con ese id o, si lo
            hay, 409 si otro empleado ya tiene ese email.
    """
    # Este orden decide el error si se dan los dos a la vez (P-28).
    buscar_empleado(id)
    comprobar_email_libre(datos.email, id_excluido=id)
    return storage.actualizar_empleado(id, datos)


@router.delete(
    "/{id}", response_model=Empleado, status_code=status.HTTP_200_OK
)
async def dar_de_baja(id: IdEmpleado) -> Empleado:
    """Da de baja a un empleado, que sigue en el directorio.

    Solo cambia `activo`, que pasa a `false`. Si ya estaba de baja, se
    acepta y sigue de baja.

    Args:
        id: Id del empleado.

    Returns:
        El empleado, ya de baja.

    Raises:
        HTTPException: 404 si no hay ningún empleado con ese id.
    """
    buscar_empleado(id)
    return storage.dar_de_baja(id)
