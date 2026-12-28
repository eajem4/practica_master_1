"""Empleados y contratos, guardados en una base de datos SQLite.

No hay ninguna copia de los datos en memoria. `RUTA_DB` se consulta en cada
acceso, así que puede sustituirse por otra ruta, como hacen los tests.
"""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import date
from itertools import combinations, groupby
from pathlib import Path
from typing import Any

from app.models import (
    Cargo,
    Contrato,
    ContratoCrear,
    Empleado,
    EmpleadoActualizar,
    EmpleadoCrear,
    Solape,
    TipoContrato,
    normalizar_nombre,
)

RUTA_DB: Path = Path("db/empleados.db")

TABLAS: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS empleados (
        id INTEGER PRIMARY KEY,
        nombre TEXT NOT NULL,
        email TEXT NOT NULL,
        cargo TEXT NOT NULL,
        activo INTEGER NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS contratos (
        id_contrato INTEGER PRIMARY KEY,
        id_empleado INTEGER NOT NULL REFERENCES empleados (id),
        fecha_inicio TEXT NOT NULL,
        fecha_fin TEXT,
        salario_anual REAL NOT NULL,
        tipo TEXT NOT NULL,
        anulado INTEGER NOT NULL
    )
    """,
)
SELECT_EMPLEADOS: str = (
    "SELECT id, nombre, email, cargo, activo FROM empleados"
)
SELECT_CONTRATOS: str = (
    "SELECT id_contrato, id_empleado, fecha_inicio, fecha_fin, "
    "salario_anual, tipo, anulado FROM contratos"
)
# Códigos de SQLite que indican un fichero dañado. Los demás, como un bloqueo
# o la falta de permiso, indican que no se puede leer (P-50).
ERRORES_DE_CONTENIDO: tuple[int, ...] = (
    sqlite3.SQLITE_ERROR,
    sqlite3.SQLITE_CORRUPT,
    sqlite3.SQLITE_NOTADB,
)


# El fichero de datos solo se abre con SQLite, nunca con `open()` ni con
# `read_bytes()`: en Linux, al cerrarlo se soltarían los bloqueos que tuviera
# sobre él otra conexión de este mismo proceso.


@contextmanager
def conectar(ruta: Path, modo: str = "rw") -> Iterator[sqlite3.Connection]:
    """Abre una conexión con una base de datos y la cierra al terminar.

    No confirma los cambios: lo hace quien la usa. El modo de diario es el de
    por defecto, que no deja otros ficheros al terminar (RN-39).

    Args:
        ruta: Ruta de la base de datos.
        modo: Modo de apertura de SQLite. Con `rw`, un fichero que se ha
            borrado es un error; con `rwc`, se crea.

    Yields:
        La conexión, con las claves ajenas activadas.

    Raises:
        sqlite3.Error: Si no se puede abrir el fichero.
    """
    uri = f"{ruta.absolute().as_uri()}?mode={modo}"
    with closing(sqlite3.connect(uri, uri=True)) as conexion:
        conexion.row_factory = sqlite3.Row
        conexion.execute("PRAGMA foreign_keys = ON")
        yield conexion


def crear_tablas() -> None:
    """Crea la carpeta, el fichero de datos y las tablas que falten.

    Nunca borra datos.

    Raises:
        OSError: Si no se puede crear el fichero o alguna tabla.
    """
    try:
        if RUTA_DB.exists():
            ejecutar_tablas(RUTA_DB, "rw")
        else:
            crear_fichero()
    except (OSError, sqlite3.Error) as error:
        raise OSError(
            f"No se puede crear el fichero de datos: {RUTA_DB}"
        ) from error


def ejecutar_tablas(ruta: Path, modo: str) -> None:
    """Crea en una base de datos las tablas que falten.

    Args:
        ruta: Ruta de la base de datos.
        modo: Modo de apertura, como en `conectar`.

    Raises:
        sqlite3.Error: Si no se puede abrir o escribir el fichero.
    """
    # El segundo `conexion` confirma los cambios o, si hay un error, los
    # deshace.
    with conectar(ruta, modo) as conexion, conexion:
        for tabla in TABLAS:
            conexion.execute(tabla)


def crear_fichero() -> None:
    """Crea el fichero de datos, con las tablas vacías, completo o nada.

    Lo prepara con un nombre temporal y le pone el definitivo al final: si
    el proceso se interrumpe, no queda un fichero a medias (RN-37).

    Raises:
        OSError: Si no se puede crear la carpeta o el fichero, o si este ya
            existe.
        sqlite3.Error: Si no se pueden crear las tablas.
    """
    RUTA_DB.parent.mkdir(parents=True, exist_ok=True)
    temporal = RUTA_DB.with_name(f"{RUTA_DB.name}.tmp")
    borrar_temporales(temporal)
    try:
        ejecutar_tablas(temporal, "rwc")
        # Si queda el diario de una base de datos borrada, SQLite metería sus
        # datos antiguos en la nueva.
        borrar_diario(RUTA_DB)
        # `os.link` falla si ya hay un fichero de datos; `os.replace` lo
        # sustituiría sin avisar.
        os.link(temporal, RUTA_DB)
    finally:
        borrar_temporales(temporal)


def borrar_temporales(temporal: Path) -> None:
    """Borra, si existen, el fichero temporal y su diario.

    Args:
        temporal: Ruta del fichero temporal.

    Raises:
        OSError: Si alguno existe y no se puede borrar.
    """
    temporal.unlink(missing_ok=True)
    borrar_diario(temporal)


def borrar_diario(ruta: Path) -> None:
    """Borra, si existe, el diario (`-journal`) de una base de datos.

    Args:
        ruta: Ruta de la base de datos, no la del diario.

    Raises:
        OSError: Si el diario existe y no se puede borrar.
    """
    ruta.with_name(f"{ruta.name}-journal").unlink(missing_ok=True)


def comprobar_fichero() -> None:
    """Comprueba el fichero de datos entero, sin cambiar sus datos.

    Solo se usa al arrancar: cada petición valida únicamente las filas que
    lee (P-53).

    Raises:
        OSError: Si no se puede leer, por ejemplo porque está bloqueado o
            falta el permiso.
        ValueError: Si está dañado, es decir, si no cumple RN-35.
    """
    danado = f"Fichero de datos dañado: {RUTA_DB}"
    try:
        with conectar(RUTA_DB) as conexion:
            # Una sola transacción, para que las tres lecturas vean los
            # mismos datos.
            conexion.execute("BEGIN")
            integridad = conexion.execute("PRAGMA integrity_check").fetchall()
            empleados = [
                leer_empleado(fila)
                for fila in conexion.execute(SELECT_EMPLEADOS)
            ]
            contratos = [
                leer_contrato(fila)
                for fila in conexion.execute(SELECT_CONTRATOS)
            ]
    except sqlite3.Error as error:
        # Un texto que no es UTF-8 da un error sin código, y es un daño.
        codigo = getattr(error, "sqlite_errorcode", sqlite3.SQLITE_ERROR)
        # SQLite puede dar un código extendido; el básico es su último byte.
        if codigo & 0xFF in ERRORES_DE_CONTENIDO:
            raise ValueError(danado) from error
        raise OSError(
            f"No se puede leer el fichero de datos: {RUTA_DB}"
        ) from error
    except ValueError as error:
        raise ValueError(danado) from error
    # Los ids repetidos y los contratos sin empleado se buscan aquí porque las
    # tablas pueden no tener las restricciones que los impiden (P-47).
    ids = {empleado.id for empleado in empleados}
    ids_contrato = {contrato.id_contrato for contrato in contratos}
    if (
        [fila[0] for fila in integridad] != ["ok"]
        or len(ids) != len(empleados)
        or len(ids_contrato) != len(contratos)
        or any(contrato.id_empleado not in ids for contrato in contratos)
    ):
        raise ValueError(danado)


def leer_empleado(fila: sqlite3.Row) -> Empleado:
    """Convierte una fila de la tabla `empleados` en un empleado.

    Args:
        fila: Fila con las columnas de `SELECT_EMPLEADOS`.

    Returns:
        El empleado, validado sin convertir los tipos de sus datos.

    Raises:
        ValueError: Si algún dato no es válido.
    """
    datos: dict[str, Any] = dict(fila)
    datos["cargo"] = Cargo(datos["cargo"])
    datos["activo"] = leer_booleano(datos["activo"])
    return Empleado.model_validate(datos, strict=True)


def leer_contrato(fila: sqlite3.Row) -> Contrato:
    """Convierte una fila de la tabla `contratos` en un contrato.

    No comprueba si existe su empleado.

    Args:
        fila: Fila con las columnas de `SELECT_CONTRATOS`.

    Returns:
        El contrato, anulado o no, validado como en `leer_empleado`.

    Raises:
        ValueError: Si algún dato no es válido.
    """
    datos: dict[str, Any] = dict(fila)
    datos["tipo"] = TipoContrato(datos["tipo"])
    datos["anulado"] = leer_booleano(datos["anulado"])
    return Contrato.model_validate(datos, strict=True)


def leer_booleano(valor: object) -> bool:
    """Convierte en booleano el 0 o el 1 con que se guarda en SQLite.

    Args:
        valor: Valor leído de la base de datos.

    Returns:
        `True` si es 1 y `False` si es 0.

    Raises:
        ValueError: Si es cualquier otro valor.
    """
    # `type` y no solo la comparación, porque `1.0` y `True` son iguales a 1.
    if type(valor) is not int or valor not in (0, 1):
        raise ValueError("El valor debe ser 0 o 1")
    return valor == 1


def consultar(
    sentencia: str, valores: tuple[int | None, ...] = ()
) -> list[sqlite3.Row]:
    """Ejecuta una consulta en el fichero de datos.

    Args:
        sentencia: Sentencia `SELECT`, con un `?` por cada valor.
        valores: Valores de la consulta, en el mismo orden.

    Returns:
        Las filas encontradas, sin validar.

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
    """
    with conectar(RUTA_DB) as conexion:
        return conexion.execute(sentencia, valores).fetchall()


def guardar(sentencia: str, valores: dict[str, Any]) -> None:
    """Guarda un cambio en el fichero de datos, entero o nada.

    Args:
        sentencia: Sentencia `INSERT` o `UPDATE`, con un `:nombre` por cada
            valor.
        valores: Valores del cambio, por su nombre.

    Raises:
        OverflowError: Si un entero no cabe en SQLite.
        sqlite3.Error: Si no se puede escribir el fichero.
        ValueError: Si el cambio no afecta a ninguna fila.
    """
    # La conexión es distinta de la que lee antes los datos: así, un 404 o un
    # 409 no dependen de que se pueda escribir (P-51). El segundo `conexion`
    # confirma el cambio o, si hay un error, lo deshace.
    with conectar(RUTA_DB) as conexion, conexion:
        if conexion.execute(sentencia, valores).rowcount == 0:
            raise ValueError("Los datos que se modifican ya no existen")


def limitar_id(id_buscado: int) -> int | None:
    """Prepara un id para buscarlo en la base de datos.

    Args:
        id_buscado: Id de la petición, que puede ser cualquier entero.

    Returns:
        El mismo id o, si no cabe en un entero de SQLite, `None`.
    """
    # Un entero mayor daría un `OverflowError`. `None` es `NULL`, que no
    # coincide con ninguna fila: el id no existe (HU-17-C2).
    return id_buscado if -(2**63) <= id_buscado < 2**63 else None


def consultar_ids_y_emails() -> list[sqlite3.Row]:
    """Lee el id y el email de todos los empleados.

    No valida los demás datos: ni el alta ni la actualización los necesitan
    (P-54).

    Returns:
        Una fila por empleado, con las columnas `id` y `email`.

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si algún id no es un entero o algún email no es un
            texto.
    """
    filas = consultar("SELECT id, email FROM empleados")
    if any(
        type(fila["id"]) is not int or type(fila["email"]) is not str
        for fila in filas
    ):
        raise ValueError("Hay un empleado con un id o un email no válido")
    return filas


def consultar_ids_de_contratos() -> list[int]:
    """Lee los ids de todos los contratos, también los anulados.

    Returns:
        Los ids, sin un orden concreto.

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si algún id no es un entero.
    """
    ids: list[int] = [
        fila["id_contrato"]
        for fila in consultar("SELECT id_contrato FROM contratos")
    ]
    if any(type(id_contrato) is not int for id_contrato in ids):
        raise ValueError("Hay un contrato con un id no válido")
    return ids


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
        OverflowError: Si el id no cabe en un entero de SQLite. El empleado
            no queda registrado.
        sqlite3.Error: Si no se puede leer o escribir el fichero. El
            empleado no queda registrado.
        ValueError: Si el id o el email de algún empleado guardado no es
            válido.
    """
    ids = [fila["id"] for fila in consultar_ids_y_emails()]
    empleado = Empleado(
        id=max(ids, default=0) + 1, activo=True, **datos.model_dump()
    )
    guardar(
        "INSERT INTO empleados (id, nombre, email, cargo, activo) "
        "VALUES (:id, :nombre, :email, :cargo, :activo)",
        empleado.model_dump(mode="json"),
    )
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
        sqlite3.Error: Si no se puede escribir el fichero. El empleado no
            cambia.
        ValueError: Si el empleado ya no está en el fichero.
    """
    return sustituir_empleado(Empleado(id=id_empleado, **datos.model_dump()))


def dar_de_baja(empleado: Empleado) -> Empleado:
    """Deja de baja a un empleado, sin borrarlo, y lo guarda.

    Si ya estaba de baja, sigue igual.

    Args:
        empleado: Empleado del directorio, tal como está guardado.

    Returns:
        El empleado con `activo=False`.

    Raises:
        sqlite3.Error: Si no se puede escribir el fichero. El empleado no
            cambia.
        ValueError: Si el empleado ya no está en el fichero.
    """
    # Copia sin validar: los demás campos se conservan tal cual (RN-19).
    return sustituir_empleado(empleado.model_copy(update={"activo": False}))


def sustituir_empleado(nuevo: Empleado) -> Empleado:
    """Pone un empleado en el lugar del que tiene su mismo id y lo guarda.

    Args:
        nuevo: Empleado ya modificado, con el id de uno del directorio.

    Returns:
        El mismo empleado que recibe.

    Raises:
        sqlite3.Error: Si no se puede escribir el fichero. El empleado no
            cambia.
        ValueError: Si el empleado ya no está en el fichero.
    """
    guardar(
        "UPDATE empleados SET nombre = :nombre, email = :email, "
        "cargo = :cargo, activo = :activo WHERE id = :id",
        nuevo.model_dump(mode="json"),
    )
    return nuevo


def existe_email(email: str, id_excluido: int | None = None) -> bool:
    """Indica si algún empleado, activo o de baja, tiene ese email.

    Args:
        email: Email que se busca, sin distinguir mayúsculas y minúsculas.
        id_excluido: Id del empleado que no se tiene en cuenta, o `None`
            para buscar entre todos.

    Returns:
        `True` si ya hay un empleado con ese email, sin contar el excluido.

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si el id o el email de algún empleado guardado no es
            válido.
    """
    # Se compara en Python: `LOWER` de SQL solo cambia las letras ASCII.
    return any(
        fila["email"].lower() == email.lower()
        for fila in consultar_ids_y_emails()
        if fila["id"] != id_excluido
    )


def obtener_empleado(id_empleado: int) -> Empleado | None:
    """Busca un empleado por su id.

    Args:
        id_empleado: Id del empleado.

    Returns:
        El empleado, activo o de baja, o `None` si no existe.

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si el empleado guardado no es válido.
    """
    filas = consultar(
        f"{SELECT_EMPLEADOS} WHERE id = ?", (limitar_id(id_empleado),)
    )
    return leer_empleado(filas[0]) if filas else None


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

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si algún empleado guardado no es válido.
    """
    # Se leen todos antes de filtrar: uno no válido es un error aunque los
    # filtros lo dejen fuera (P-54).
    empleados = [leer_empleado(fila) for fila in consultar(SELECT_EMPLEADOS)]
    # Se compara con `None` porque `activo=False` también es un filtro.
    encontrados = [
        empleado
        for empleado in empleados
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
        OverflowError: Si el id no cabe en un entero de SQLite. El contrato
            no queda registrado.
        sqlite3.Error: Si no se puede leer o escribir el fichero. El
            contrato no queda registrado.
        ValueError: Si el id de algún contrato guardado no es válido.
    """
    contrato = Contrato(
        id_contrato=max(consultar_ids_de_contratos(), default=0) + 1,
        id_empleado=id_empleado,
        **datos.model_dump(),
    )
    guardar(
        "INSERT INTO contratos (id_contrato, id_empleado, fecha_inicio, "
        "fecha_fin, salario_anual, tipo, anulado) "
        "VALUES (:id_contrato, :id_empleado, :fecha_inicio, "
        ":fecha_fin, :salario_anual, :tipo, :anulado)",
        preparar_contrato(contrato),
    )
    return contrato


def preparar_contrato(contrato: Contrato) -> dict[str, Any]:
    """Prepara los datos de un contrato para guardarlos.

    Args:
        contrato: Contrato que se va a guardar.

    Returns:
        El valor de cada columna de la tabla `contratos`, por su nombre.
    """
    # `anulado` se añade aparte porque `Contrato` lo omite si es `False`.
    return contrato.model_dump(mode="json") | {"anulado": contrato.anulado}


def obtener_contrato(id_contrato: int) -> Contrato | None:
    """Busca un contrato por su id.

    Args:
        id_contrato: Id del contrato.

    Returns:
        El contrato, anulado o no, o `None` si no existe.

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si el contrato guardado no es válido.
    """
    filas = consultar(
        f"{SELECT_CONTRATOS} WHERE id_contrato = ?",
        (limitar_id(id_contrato),),
    )
    return leer_contrato(filas[0]) if filas else None


def corregir_contrato(contrato: Contrato, datos: ContratoCrear) -> Contrato:
    """Sustituye los datos de un contrato, salvo sus ids, y los guarda.

    No comprueba si el contrato está anulado: lo hace antes quien la llama.
    Si lo estuviera, dejaría de estarlo.

    Args:
        contrato: Contrato registrado, tal como está guardado.
        datos: Datos nuevos, ya validados.

    Returns:
        El contrato con los datos nuevos y el mismo empleado.

    Raises:
        sqlite3.Error: Si no se puede escribir el fichero. El contrato no
            cambia.
        ValueError: Si el contrato ya no está en el fichero.
    """
    return sustituir_contrato(
        Contrato(
            id_contrato=contrato.id_contrato,
            id_empleado=contrato.id_empleado,
            **datos.model_dump(),
        )
    )


def anular_contrato(contrato: Contrato) -> Contrato:
    """Marca un contrato como anulado, sin borrarlo, y lo guarda.

    Si ya estaba anulado, sigue igual.

    Args:
        contrato: Contrato registrado, tal como está guardado.

    Returns:
        El contrato con `anulado=True`.

    Raises:
        sqlite3.Error: Si no se puede escribir el fichero. El contrato no
            cambia.
        ValueError: Si el contrato ya no está en el fichero.
    """
    # Copia sin validar: solo cambia la marca y los demás datos, que ya se
    # validaron, se conservan tal cual (RN-27).
    return sustituir_contrato(contrato.model_copy(update={"anulado": True}))


def sustituir_contrato(nuevo: Contrato) -> Contrato:
    """Pone un contrato en el lugar del que tiene su mismo id y lo guarda.

    Args:
        nuevo: Contrato ya modificado, con el id de uno registrado.

    Returns:
        El mismo contrato que recibe.

    Raises:
        sqlite3.Error: Si no se puede escribir el fichero. El contrato no
            cambia.
        ValueError: Si el contrato ya no está en el fichero.
    """
    guardar(
        "UPDATE contratos SET fecha_inicio = :fecha_inicio, "
        "fecha_fin = :fecha_fin, salario_anual = :salario_anual, "
        "tipo = :tipo, anulado = :anulado WHERE id_contrato = :id_contrato",
        preparar_contrato(nuevo),
    )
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

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si algún contrato guardado del empleado no es válido.
    """
    # Se leen todos los suyos antes de filtrar: uno no válido es un error
    # aunque los filtros lo dejen fuera (P-54).
    contratos = [
        leer_contrato(fila)
        for fila in consultar(
            f"{SELECT_CONTRATOS} WHERE id_empleado = ?",
            (limitar_id(id_empleado),),
        )
    ]
    encontrados = [
        contrato for contrato in contratos if contrato.anulado == anulados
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

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si algún contrato guardado no es válido.
    """
    contratos = [leer_contrato(fila) for fila in consultar(SELECT_CONTRATOS)]
    encontrados = [
        contrato
        for contrato in contratos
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

    Raises:
        sqlite3.Error: Si no se puede leer el fichero.
        ValueError: Si algún contrato guardado no es válido.
    """
    contratos = [leer_contrato(fila) for fila in consultar(SELECT_CONTRATOS)]
    # Este orden sirve para `groupby`, que solo agrupa elementos seguidos, y
    # hace que las parejas salgan ya ordenadas, con el id menor primero.
    sin_anular = sorted(
        (contrato for contrato in contratos if not contrato.anulado),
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
