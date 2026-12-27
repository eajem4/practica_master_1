from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app import storage
from app.models import Contrato, ContratoCrear, FiltrosContratos
from app.routers.empleados import IdEmpleado, buscar_empleado

router = APIRouter(prefix="/empleados/{id}/contratos", tags=["contratos"])


@router.post(
    "", response_model=Contrato, status_code=status.HTTP_201_CREATED
)
async def registrar_contrato(id: IdEmpleado, datos: ContratoCrear):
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
):
    buscar_empleado(id)
    return storage.listar_contratos(id, filtros.vencidos)
