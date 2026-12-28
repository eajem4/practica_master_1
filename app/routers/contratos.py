"""Endpoints de los contratos de cada empleado y de toda la empresa."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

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
router_contratos = APIRouter(prefix="/contratos", tags=["contratos"])


def buscar_contrato(id_contrato: int) -> Contrato:
    contrato = storage.obtener_contrato(id_contrato)
    if contrato is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contrato no encontrado",
        )
    return contrato


# Los endpoints son `async def` sin `await` a propósito, por el motivo que
# se explica en `app/routers/empleados.py`.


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
    return storage.listar_contratos_por_fin(
        filtros.fin_desde, filtros.fin_hasta, filtros.anulados
    )


@router_contratos.get(
    "/solapados", response_model=list[Solape], status_code=status.HTTP_200_OK
)
async def listar_solapes(
    filtros: Annotated[SinFiltros, Query()],
) -> list[Solape]:
    return storage.listar_solapes()


@router_contratos.get(
    "/{id_contrato}", response_model=Contrato, status_code=status.HTTP_200_OK
)
async def consultar_contrato(id_contrato: int) -> Contrato:
    return buscar_contrato(id_contrato)


@router_contratos.put(
    "/{id_contrato}", response_model=Contrato, status_code=status.HTTP_200_OK
)
async def corregir_contrato(
    id_contrato: int, datos: ContratoCrear
) -> Contrato:
    if buscar_contrato(id_contrato).anulado:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El contrato está anulado",
        )
    return storage.corregir_contrato(id_contrato, datos)


@router_contratos.delete(
    "/{id_contrato}", response_model=Contrato, status_code=status.HTTP_200_OK
)
async def anular_contrato(id_contrato: int) -> Contrato:
    buscar_contrato(id_contrato)
    return storage.anular_contrato(id_contrato)
