"""Endpoints de los contratos de cada empleado y de toda la empresa."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app import storage
from app.models import (
    Contrato,
    ContratoCrear,
    FiltrosContratos,
    FiltrosFinContratos,
    SinFiltros,
    Solape,
)
from app.routers.empleados import IdEmpleado, buscar_empleado

router: APIRouter = APIRouter(
    prefix="/empleados/{id}/contratos", tags=["contratos"]
)
router_contratos: APIRouter = APIRouter(
    prefix="/contratos", tags=["contratos"]
)

IdContrato = Annotated[int, Path(description="Id del contrato")]


def buscar_contrato(id_contrato: int) -> Contrato:
    """Busca un contrato y responde con un error si no existe.

    Args:
        id_contrato: Id del contrato.

    Returns:
        El contrato con ese id, anulado o no.

    Raises:
        HTTPException: 404 si no hay ningún contrato con ese id.
    """
    contrato = storage.obtener_contrato(id_contrato)
    if contrato is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contrato no encontrado",
        )
    return contrato


# Los endpoints son `async def` sin `await` a propósito, como los de
# `app/routers/empleados.py`: así, otra petición no se intercala entre
# comprobar el empleado o el contrato y guardar el cambio.


@router.post(
    "", response_model=Contrato, status_code=status.HTTP_201_CREATED
)
async def registrar_contrato(id: IdEmpleado, datos: ContratoCrear) -> Contrato:
    """Registra un contrato de un empleado activo.

    Un empleado puede tener varios contratos, también con fechas solapadas.

    Args:
        id: Id del empleado.
        datos: Fechas, salario anual y tipo del contrato.

    Returns:
        El contrato creado, con el id que le asigna el sistema.

    Raises:
        HTTPException: 404 si no hay ningún empleado con ese id o, si lo
            hay, 409 si está de baja.
    """
    if not buscar_empleado(id).activo:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El empleado está de baja",
        )
    return storage.crear_contrato(id, datos)


@router.get(
    "", response_model=list[Contrato], status_code=status.HTTP_200_OK
)
async def listar_contratos(
    id: IdEmpleado, filtros: Annotated[FiltrosContratos, Query()]
) -> list[Contrato]:
    """Lista los contratos de un empleado, activo o de baja, por id.

    Con el filtro `vencidos`, solo aparecen los que terminaron antes de hoy
    o solo los demás. Los anulados solo aparecen con el filtro `anulados`, y
    entonces no aparece ningún otro. Si no hay ninguno, la lista está vacía.

    Args:
        id: Id del empleado.
        filtros: Filtros opcionales por contratos vencidos y anulados.

    Returns:
        Los contratos encontrados, de menor a mayor id.

    Raises:
        HTTPException: 404 si no hay ningún empleado con ese id.
    """
    buscar_empleado(id)
    return storage.listar_contratos(id, filtros.vencidos, filtros.anulados)


@router_contratos.get(
    "", response_model=list[Contrato], status_code=status.HTTP_200_OK
)
async def listar_contratos_por_fin(
    filtros: Annotated[FiltrosFinContratos, Query()],
) -> list[Contrato]:
    """Lista los contratos de la empresa que terminan entre dos fechas.

    Las dos fechas se incluyen, y los contratos sin fecha de fin no aparecen
    nunca. Los anulados solo aparecen con el filtro `anulados`, y entonces
    no aparece ningún otro. Si no hay ninguno, la lista está vacía.

    Args:
        filtros: Las dos fechas, obligatorias, y el filtro opcional por
            contratos anulados.

    Returns:
        Los contratos encontrados, de menor a mayor id.
    """
    return storage.listar_contratos_por_fin(
        filtros.fin_desde, filtros.fin_hasta, filtros.anulados
    )


# Antes que `/{id_contrato}`: FastAPI usa la primera ruta que coincide y, si
# no, tomaría `solapados` por un id no válido y respondería 422.
@router_contratos.get(
    "/solapados",
    response_model=list[Solape],
    status_code=status.HTTP_200_OK,
    # FastAPI no lo declara solo, porque `SinFiltros` no tiene campos.
    responses={
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": "La consulta lleva algún parámetro"
        }
    },
)
async def listar_solapes(
    filtros: Annotated[SinFiltros, Query()],
) -> list[Solape]:
    """Lista las parejas de contratos solapados de toda la empresa.

    Dos contratos sin anular del mismo empleado se solapan si tienen algún
    día en común. Un contrato sin fecha de fin no termina nunca. Si no hay
    ningún solape, la lista está vacía.

    Args:
        filtros: No tiene campos y no se usa; está para rechazar cualquier
            parámetro de la consulta.

    Returns:
        Los solapes, ordenados por el id del empleado y los de los dos
        contratos.
    """
    return storage.listar_solapes()


@router_contratos.get(
    "/{id_contrato}", response_model=Contrato, status_code=status.HTTP_200_OK
)
async def consultar_contrato(id_contrato: IdContrato) -> Contrato:
    """Devuelve un contrato, esté anulado o no.

    Args:
        id_contrato: Id del contrato.

    Returns:
        El contrato con ese id.

    Raises:
        HTTPException: 404 si no hay ningún contrato con ese id.
    """
    return buscar_contrato(id_contrato)


@router_contratos.put(
    "/{id_contrato}", response_model=Contrato, status_code=status.HTTP_200_OK
)
async def corregir_contrato(
    id_contrato: IdContrato, datos: ContratoCrear
) -> Contrato:
    """Sustituye los datos de un contrato, salvo su id y su empleado.

    Da igual que el empleado esté activo o de baja. El contrato puede quedar
    solapado con otro.

    Args:
        id_contrato: Id del contrato.
        datos: Fechas, salario anual y tipo del contrato; se envían todos,
            aunque no cambien. Si el tipo es `indefinido` y no se envía
            `fecha_fin`, el contrato queda sin fecha de fin.

    Returns:
        El contrato con los datos nuevos, tal como se guardan.

    Raises:
        HTTPException: 404 si no hay ningún contrato con ese id o, si lo
            hay, 409 si está anulado.
    """
    contrato = buscar_contrato(id_contrato)
    if contrato.anulado:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El contrato está anulado",
        )
    return storage.corregir_contrato(contrato, datos)


@router_contratos.delete(
    "/{id_contrato}", response_model=Contrato, status_code=status.HTTP_200_OK
)
async def anular_contrato(id_contrato: IdContrato) -> Contrato:
    """Anula un contrato, que sigue guardado con todos sus datos.

    No se puede deshacer. Si ya estaba anulado, se acepta y sigue anulado.

    Args:
        id_contrato: Id del contrato.

    Returns:
        El contrato, ya anulado.

    Raises:
        HTTPException: 404 si no hay ningún contrato con ese id.
    """
    return storage.anular_contrato(buscar_contrato(id_contrato))
