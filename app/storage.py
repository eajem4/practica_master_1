"""Directorio de empleados en memoria, guardado en un fichero JSON.

`RUTA_DB` se consulta en cada carga y en cada guardado, así que puede
sustituirse por otra ruta, como hacen los tests.
"""

import json
import os
from pathlib import Path

from app.models import Cargo, Empleado, EmpleadoCrear, FicheroDatos

RUTA_DB: Path = Path("db/empleados.json")

empleados: dict[int, Empleado] = {}


def reset() -> None:
    """Vacía el directorio en memoria, sin tocar el fichero de datos."""
    empleados.clear()


def cargar() -> None:
    """Sustituye el directorio en memoria por el contenido del fichero.

    Si el fichero no existe, el directorio queda vacío. Los valores se
    conservan tal como están guardados, sin normalizarlos.

    Raises:
        ValueError: Si el fichero no es un JSON válido, no cumple el
            formato de `FicheroDatos` o repite algún id. El directorio en
            memoria no cambia.
    """
    if not RUTA_DB.exists():
        empleados.clear()
        return
    try:
        # Estricta: no convierte tipos, como "1" en 1 o "true" en True.
        datos = FicheroDatos.model_validate_json(
            RUTA_DB.read_bytes(), strict=True
        )
    except ValueError as error:
        raise ValueError(f"Fichero de datos dañado: {RUTA_DB}") from error
    cargados = {empleado.id: empleado for empleado in datos.empleados}
    if len(cargados) != len(datos.empleados):
        raise ValueError(f"Fichero de datos dañado: {RUTA_DB}")
    empleados.clear()
    empleados.update(cargados)


def guardar(lista_empleados: list[Empleado]) -> None:
    """Escribe en el fichero de datos la lista de empleados completa.

    Escribe primero un fichero temporal y después sustituye con él el de
    datos. Así, si el guardado falla o el proceso se interrumpe, el fichero
    de datos nunca queda a medias (RN-13).

    Args:
        lista_empleados: Todos los empleados que debe contener el fichero.

    Raises:
        OSError: Si no se puede escribir el fichero. El de datos no cambia
            y el temporal se borra.
    """
    contenido = {
        "empleados": [
            empleado.model_dump(mode="json") for empleado in lista_empleados
        ],
        "contratos": [],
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
    """
    nuevo_id = max(empleados, default=0) + 1
    empleado = Empleado(id=nuevo_id, activo=True, **datos.model_dump())
    # Primero el fichero: si falla, el alta no queda solo en memoria.
    guardar([*empleados.values(), empleado])
    empleados[nuevo_id] = empleado
    return empleado


def actualizar_empleado(id_empleado, datos):
    return sustituir_empleado(Empleado(id=id_empleado, **datos.model_dump()))


def dar_de_baja(id_empleado):
    return sustituir_empleado(
        empleados[id_empleado].model_copy(update={"activo": False})
    )


def sustituir_empleado(nuevo):
    guardar(
        [
            nuevo if empleado.id == nuevo.id else empleado
            for empleado in empleados.values()
        ]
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
    cargo: Cargo | None, activo: bool | None
) -> list[Empleado]:
    """Lista los empleados que cumplen todos los filtros indicados.

    Args:
        cargo: Cargo que deben tener, o `None` para no filtrar por cargo.
        activo: `True` para los activos, `False` para los de baja o `None`
            para no filtrar por estado.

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
    ]
    return sorted(encontrados, key=lambda empleado: empleado.id)
