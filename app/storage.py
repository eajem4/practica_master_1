"""Empleados y contratos en memoria, guardados en un fichero JSON.

`RUTA_DB` se consulta en cada carga y en cada guardado, así que puede
sustituirse por otra ruta, como hacen los tests.
"""

import json
import os
from datetime import date
from itertools import combinations, groupby
from pathlib import Path

from app.models import (
    Cargo,
    Contrato,
    ContratoCrear,
    Empleado,
    EmpleadoActualizar,
    EmpleadoCrear,
    FicheroDatos,
    Solape,
    normalizar_nombre,
)

RUTA_DB: Path = Path("db/empleados.json")

empleados: dict[int, Empleado] = {}
contratos: dict[int, Contrato] = {}


def reset() -> None:
    """Vacía el directorio en memoria, sin tocar el fichero de datos.

    Quita los empleados y los contratos.
    """
    empleados.clear()
    contratos.clear()


def cargar() -> None:
    """Sustituye el directorio en memoria por el contenido del fichero.

    Si el fichero no existe, el directorio queda vacío. Los valores se
    conservan tal como están guardados, sin normalizarlos.

    Raises:
        ValueError: Si el fichero no es un JSON válido, no cumple el
            formato de `FicheroDatos`, repite algún id o tiene un contrato
            de un empleado que no existe. El directorio en memoria no
            cambia.
    """
    if not RUTA_DB.exists():
        reset()
        return
    try:
        # Estricta: no convierte tipos, como "1" en 1 o "true" en True.
        datos = FicheroDatos.model_validate_json(
            RUTA_DB.read_bytes(), strict=True
        )
    except ValueError as error:
        raise ValueError(f"Fichero de datos dañado: {RUTA_DB}") from error
    cargados = {empleado.id: empleado for empleado in datos.empleados}
    contratos_cargados = {
        contrato.id_contrato: contrato for contrato in datos.contratos
    }
    if (
        len(cargados) != len(datos.empleados)
        or len(contratos_cargados) != len(datos.contratos)
        or any(
            contrato.id_empleado not in cargados
            for contrato in datos.contratos
        )
    ):
        raise ValueError(f"Fichero de datos dañado: {RUTA_DB}")
    reset()
    empleados.update(cargados)
    contratos.update(contratos_cargados)


def guardar(
    lista_empleados: list[Empleado], lista_contratos: list[Contrato]
) -> None:
    """Escribe en el fichero de datos las dos listas completas.

    Escribe primero un fichero temporal y después sustituye con él el de
    datos. Así, si el guardado falla o el proceso se interrumpe, el fichero
    de datos nunca queda a medias (RN-13).

    Args:
        lista_empleados: Todos los empleados que debe contener el fichero.
        lista_contratos: Todos los contratos que debe contener el fichero.

    Raises:
        OSError: Si no se puede escribir el fichero. El de datos no cambia
            y el temporal se borra.
        ValueError: Si el id de un empleado o de un contrato tiene
            demasiadas cifras para escribirlo. El fichero de datos no
            cambia.
    """
    contenido = {
        "empleados": [
            empleado.model_dump(mode="json") for empleado in lista_empleados
        ],
        "contratos": [
            contrato.model_dump(mode="json") for contrato in lista_contratos
        ],
    }
    texto = json.dumps(contenido, ensure_ascii=False, indent=2)
    # En la misma carpeta: `os.replace` solo sustituye el fichero de una vez
    # si los dos están en el mismo sistema de ficheros.
    temporal = RUTA_DB.with_name(f"{RUTA_DB.name}.tmp")
    try:
        temporal.write_text(texto, encoding="utf-8")
        os.replace(temporal, RUTA_DB)
    except Exception:
        temporal.unlink(missing_ok=True)
        raise


def crear_empleado(datos: EmpleadoCrear) -> Empleado:
    """Da de alta a un empleado activo y lo guarda en el fichero.

    No comprueba si el email está repetido: lo hace antes quien la llama,
    con `existe_email`.

    Args:
        datos: Datos del alta, ya validados.

    Returns:
        El empleado creado. Su id es el mayor del directorio más 1, o 1 si
        está vacío.

    Raises:
        OSError: Si no se puede escribir el fichero.
        ValueError: Si el id del empleado tiene demasiadas cifras para
            escribirlo. El empleado no queda registrado.
    """
    nuevo_id = max(empleados, default=0) + 1
    empleado = Empleado(id=nuevo_id, activo=True, **datos.model_dump())
    # Primero el fichero: si falla, el alta no queda solo en memoria.
    guardar([*empleados.values(), empleado], list(contratos.values()))
    empleados[nuevo_id] = empleado
    return empleado


def actualizar_empleado(
    id_empleado: int, datos: EmpleadoActualizar
) -> Empleado:
    """Sustituye los datos de un empleado, salvo el id, y los guarda.

    No comprueba si el empleado existe ni si el email está repetido: lo
    hace antes quien la llama, con `obtener_empleado` y `existe_email`.

    Args:
        id_empleado: Id de un empleado del directorio.
        datos: Datos nuevos, ya validados.

    Returns:
        El empleado con los datos nuevos.

    Raises:
        OSError: Si no se puede escribir el fichero. El empleado no cambia.
    """
    return sustituir_empleado(Empleado(id=id_empleado, **datos.model_dump()))


def dar_de_baja(id_empleado: int) -> Empleado:
    """Deja de baja a un empleado, sin borrarlo, y lo guarda.

    Si ya estaba de baja, sigue igual.

    Args:
        id_empleado: Id del empleado.

    Returns:
        El empleado con `activo=False`.

    Raises:
        KeyError: Si no hay ningún empleado con ese id.
        OSError: Si no se puede escribir el fichero. El empleado no cambia.
    """
    # Copia sin validar: los demás campos se conservan tal cual (RN-19).
    return sustituir_empleado(
        empleados[id_empleado].model_copy(update={"activo": False})
    )


def sustituir_empleado(nuevo: Empleado) -> Empleado:
    """Pone un empleado en el lugar del que tiene su mismo id y lo guarda.

    El orden de los empleados en el fichero no cambia.

    Args:
        nuevo: Empleado ya modificado, con el id de uno del directorio.

    Returns:
        El mismo empleado que recibe.

    Raises:
        OSError: Si no se puede escribir el fichero. El directorio en
            memoria no cambia.
    """
    # Primero el fichero: si falla, el cambio no queda solo en memoria.
    guardar(
        [
            nuevo if empleado.id == nuevo.id else empleado
            for empleado in empleados.values()
        ],
        list(contratos.values()),
    )
    empleados[nuevo.id] = nuevo
    return nuevo


def existe_email(email: str, id_excluido: int | None = None) -> bool:
    """Indica si algún empleado, activo o de baja, tiene ese email.

    Args:
        email: Email que se busca, sin distinguir mayúsculas y minúsculas.
        id_excluido: Id del empleado que no se tiene en cuenta, o `None`
            para buscar entre todos.

    Returns:
        `True` si ya hay un empleado con ese email, sin contar el excluido.
    """
    return any(
        empleado.email.lower() == email.lower()
        for empleado in empleados.values()
        if empleado.id != id_excluido
    )


def obtener_empleado(id_empleado: int) -> Empleado | None:
    """Busca un empleado por su id.

    Args:
        id_empleado: Id del empleado.

    Returns:
        El empleado, activo o de baja, o `None` si no existe.
    """
    return empleados.get(id_empleado)


def listar_empleados(
    cargo: Cargo | None, activo: bool | None, nombre: str | None
) -> list[Empleado]:
    """Lista los empleados que cumplen todos los filtros indicados.

    Args:
        cargo: Cargo que deben tener, o `None` para no filtrar por cargo.
        activo: `True` para los activos, `False` para los de baja o `None`
            para no filtrar por estado.
        nombre: Texto que debe contener el nombre, ya preparado por
            `FiltrosEmpleados`, o `None` para no filtrar por nombre.

    Returns:
        Los empleados encontrados, ordenados por id de menor a mayor. La
        lista está vacía si ninguno cumple los filtros.
    """
    # Se compara con `None` porque `activo=False` también es un filtro.
    encontrados = [
        empleado
        for empleado in empleados.values()
        if (cargo is None or empleado.cargo == cargo)
        and (activo is None or empleado.activo == activo)
        and (nombre is None or nombre in normalizar_nombre(empleado.nombre))
    ]
    return sorted(encontrados, key=lambda empleado: empleado.id)


def crear_contrato(id_empleado: int, datos: ContratoCrear) -> Contrato:
    """Registra un contrato de un empleado y lo guarda en el fichero.

    No comprueba si el empleado existe ni si está activo: lo hace antes
    quien la llama.

    Args:
        id_empleado: Id de un empleado del directorio.
        datos: Datos del contrato, ya validados.

    Returns:
        El contrato creado. Su id es el mayor de todos los contratos más 1,
        o 1 si no hay ninguno.

    Raises:
        OSError: Si no se puede escribir el fichero. El contrato no queda
            registrado.
        ValueError: Si el id del contrato tiene demasiadas cifras para
            escribirlo. El contrato no queda registrado.
    """
    nuevo_id = max(contratos, default=0) + 1
    contrato = Contrato(
        id_contrato=nuevo_id, id_empleado=id_empleado, **datos.model_dump()
    )
    # Primero el fichero: si falla, el contrato no queda solo en memoria.
    guardar(list(empleados.values()), [*contratos.values(), contrato])
    contratos[nuevo_id] = contrato
    return contrato


def obtener_contrato(id_contrato: int) -> Contrato | None:
    """Busca un contrato por su id.

    Args:
        id_contrato: Id del contrato.

    Returns:
        El contrato, anulado o no, o `None` si no existe.
    """
    return contratos.get(id_contrato)


def corregir_contrato(id_contrato: int, datos: ContratoCrear) -> Contrato:
    """Sustituye los datos de un contrato, salvo sus ids, y los guarda.

    No comprueba si el contrato está anulado: lo hace antes quien la llama.
    Si lo estuviera, dejaría de estarlo.

    Args:
        id_contrato: Id del contrato.
        datos: Datos nuevos, ya validados.

    Returns:
        El contrato con los datos nuevos y el mismo empleado.

    Raises:
        KeyError: Si no hay ningún contrato con ese id.
        OSError: Si no se puede escribir el fichero. El contrato no cambia.
    """
    return sustituir_contrato(
        Contrato(
            id_contrato=id_contrato,
            id_empleado=contratos[id_contrato].id_empleado,
            **datos.model_dump(),
        )
    )


def anular_contrato(id_contrato: int) -> Contrato:
    """Marca un contrato como anulado, sin borrarlo, y lo guarda.

    Si ya estaba anulado, sigue igual.

    Args:
        id_contrato: Id del contrato.

    Returns:
        El contrato con `anulado=True`.

    Raises:
        KeyError: Si no hay ningún contrato con ese id.
        OSError: Si no se puede escribir el fichero. El contrato no cambia.
    """
    # Copia sin validar: solo cambia la marca y los demás datos, que ya se
    # validaron, se conservan tal cual (RN-27).
    return sustituir_contrato(
        contratos[id_contrato].model_copy(update={"anulado": True})
    )


def sustituir_contrato(nuevo: Contrato) -> Contrato:
    """Pone un contrato en el lugar del que tiene su mismo id y lo guarda.

    El orden de los contratos en el fichero no cambia.

    Args:
        nuevo: Contrato ya modificado, con el id de uno registrado.

    Returns:
        El mismo contrato que recibe.

    Raises:
        OSError: Si no se puede escribir el fichero. Los contratos en
            memoria no cambian.
    """
    # Primero el fichero: si falla, el cambio no queda solo en memoria.
    guardar(
        list(empleados.values()),
        [
            nuevo if contrato.id_contrato == nuevo.id_contrato else contrato
            for contrato in contratos.values()
        ],
    )
    contratos[nuevo.id_contrato] = nuevo
    return nuevo


def hoy() -> date:
    """Devuelve la fecha con la que se decide si un contrato ha vencido.

    Es una función aparte para que los tests puedan sustituirla.

    Returns:
        La fecha local del equipo donde se ejecuta la API (P-37).
    """
    return date.today()


def listar_contratos(
    id_empleado: int, vencidos: bool | None, anulados: bool
) -> list[Contrato]:
    """Lista los contratos de un empleado, anulados o sin anular.

    No comprueba si el empleado existe: lo hace antes quien la llama.

    Args:
        id_empleado: Id del empleado.
        vencidos: `True` para los que terminaron antes de hoy, `False` para
            los demás, también los que no tienen fecha de fin, o `None`
            para no filtrar.
        anulados: `True` para los anulados, `False` para los demás.

    Returns:
        Los contratos encontrados, ordenados por id de menor a mayor. La
        lista está vacía si no hay ninguno.
    """
    encontrados = [
        contrato
        for contrato in contratos.values()
        if contrato.id_empleado == id_empleado
        and contrato.anulado == anulados
    ]
    # Se compara con `None` porque `vencidos=False` también es un filtro.
    if vencidos is not None:
        fecha_hoy = hoy()
        encontrados = [
            contrato
            for contrato in encontrados
            if vencidos
            == (
                contrato.fecha_fin is not None
                and contrato.fecha_fin < fecha_hoy
            )
        ]
    return sorted(encontrados, key=lambda contrato: contrato.id_contrato)


def listar_contratos_por_fin(
    fin_desde: date, fin_hasta: date, anulados: bool
) -> list[Contrato]:
    """Lista los contratos de la empresa que terminan entre dos fechas.

    Los que no tienen fecha de fin no aparecen nunca.

    Args:
        fin_desde: Primera fecha de fin que se busca, incluida.
        fin_hasta: Última fecha de fin que se busca, incluida.
        anulados: `True` para los anulados, `False` para los demás.

    Returns:
        Los contratos encontrados, de empleados activos y de baja,
        ordenados por id de menor a mayor. La lista está vacía si no hay
        ninguno.
    """
    encontrados = [
        contrato
        for contrato in contratos.values()
        if contrato.fecha_fin is not None
        and fin_desde <= contrato.fecha_fin <= fin_hasta
        and contrato.anulado == anulados
    ]
    return sorted(encontrados, key=lambda contrato: contrato.id_contrato)


def listar_solapes() -> list[Solape]:
    """Busca los contratos sin anular de un mismo empleado que se solapan.

    Dos contratos se solapan si tienen algún día en común. La fecha de fin
    cuenta como día de contrato, y uno sin fecha de fin no termina nunca
    (RN-34).

    Returns:
        Un solape por cada pareja de contratos, de empleados activos y de
        baja, ordenados por el id del empleado, el del contrato menor y el
        del mayor. La lista está vacía si no hay ninguno.
    """
    # Este orden sirve para `groupby`, que solo agrupa elementos seguidos, y
    # hace que las parejas salgan ya ordenadas, con el id menor primero.
    sin_anular = sorted(
        (contrato for contrato in contratos.values() if not contrato.anulado),
        key=lambda contrato: (contrato.id_empleado, contrato.id_contrato),
    )
    solapes: list[Solape] = []
    for id_empleado, grupo in groupby(
        sin_anular, key=lambda contrato: contrato.id_empleado
    ):
        for menor, mayor in combinations(grupo, 2):
            primer_dia = max(menor.fecha_inicio, mayor.fecha_inicio)
            fechas_fin = [
                contrato.fecha_fin
                for contrato in (menor, mayor)
                if contrato.fecha_fin is not None
            ]
            ultimo_dia = min(fechas_fin, default=None)
            if ultimo_dia is None or primer_dia <= ultimo_dia:
                solapes.append(
                    Solape(
                        id_empleado=id_empleado,
                        id_contrato_menor=menor.id_contrato,
                        id_contrato_mayor=mayor.id_contrato,
                        primer_dia=primer_dia,
                        ultimo_dia=ultimo_dia,
                    )
                )
    return solapes
