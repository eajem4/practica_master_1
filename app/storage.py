"""Empleados y contratos, guardados en una base de datos PostgreSQL.

No hay ninguna copia de los datos en memoria. `URL_DB` se consulta en cada
acceso, así que puede sustituirse por otra dirección, como hacen los tests.
"""

import os
from concurrent.futures import Future
from datetime import date
from itertools import combinations, groupby
from threading import Thread
from typing import Any

import psycopg
from dotenv import load_dotenv
from psycopg.rows import DictRow, dict_row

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

# Con la ruta, solo se lee el `.env` de la carpeta de trabajo; sin ella, se
# buscaría a partir de la de `app/`. La variable del sistema manda (P-61).
load_dotenv(".env")
URL_DB: str = os.environ.get("DATABASE_URL", "")

# Segundos que se espera como mucho para conectar (P-60).
ESPERA_CONEXION: int = 5

TABLAS: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS empleados (
        id BIGINT PRIMARY KEY,
        nombre TEXT NOT NULL,
        email TEXT NOT NULL,
        cargo TEXT NOT NULL,
        activo BOOLEAN NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS contratos (
        id_contrato BIGINT PRIMARY KEY,
        id_empleado BIGINT NOT NULL REFERENCES empleados (id),
        fecha_inicio DATE NOT NULL,
        fecha_fin DATE,
        salario_anual DOUBLE PRECISION NOT NULL,
        tipo TEXT NOT NULL,
        anulado BOOLEAN NOT NULL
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
# Errores que indican unos datos dañados. `DataError` es, por ejemplo, el de
# una fecha `infinity`. Los demás de `psycopg`, como un bloqueo o la falta de
# permiso, indican que no se pueden leer (P-59).
ERRORES_DE_CONTENIDO: tuple[type[Exception], ...] = (
    ValueError,
    psycopg.DataError,
    psycopg.errors.UndefinedColumn,
    psycopg.errors.UndefinedTable,
)


def conectar() -> psycopg.Connection[DictRow]:
    """Abre una conexión con la base de datos de `URL_DB`.

    Con `with`, se cierra al salir. Cada sentencia se confirma sola, salvo
    dentro de `transaction()`.

    Returns:
        La conexión, que espera unos 5 segundos ante un bloqueo y devuelve
        las filas como diccionarios.

    Raises:
        OSError: Si no se puede conectar en unos 5 segundos. No incluye el
            error original, que puede repetir la contraseña (RN-46).
        ValueError: Si `URL_DB` está vacía.
    """
    url = URL_DB
    if not url.strip():
        raise ValueError("Falta la variable DATABASE_URL o está vacía")
    futuro: Future[psycopg.Connection[DictRow]] = Future()

    def intentar() -> None:
        try:
            conexion = psycopg.connect(
                url,
                connect_timeout=ESPERA_CONEXION,
                autocommit=True,
                row_factory=dict_row,
            )
            # Se fija aquí y no en `options`, que borraría las opciones de
            # la dirección (P-61).
            conexion.execute("SET lock_timeout = '5s'")
        except Exception as error:
            futuro.set_exception(error)
        else:
            futuro.set_result(conexion)

    # `connect_timeout` cuenta por cada servidor de la dirección, y
    # `localhost` puede ser dos. Con el hilo, el límite es para el conjunto.
    Thread(target=intentar, daemon=True).start()
    try:
        return futuro.result(timeout=ESPERA_CONEXION)
    except Exception:
        futuro.add_done_callback(cerrar_conexion_tardia)
        raise OSError(
            "No se puede conectar con la base de datos: revisa DATABASE_URL "
            "y que PostgreSQL esté en marcha"
        ) from None


def cerrar_conexion_tardia(
    futuro: Future[psycopg.Connection[DictRow]],
) -> None:
    """Cierra una conexión que se abre cuando ya nadie la espera.

    Args:
        futuro: Resultado, ya terminado, del intento de conexión. Si es un
            error, no hay nada que cerrar.
    """
    if futuro.exception() is None:
        futuro.result().close()


def hay_tablas() -> bool:
    """Indica si la base de datos ya tiene alguna de las tablas de la API.

    Returns:
        `True` si existe `empleados`, `contratos` o las dos.

    Raises:
        OSError: Si no se puede conectar con la base de datos o leerla.
        ValueError: Si `URL_DB` está vacía.
    """
    with conectar() as conexion:
        nombre = conexion.info.dbname
        try:
            filas = conexion.execute(
                "SELECT to_regclass('empleados') IS NOT NULL "
                "OR to_regclass('contratos') IS NOT NULL AS hay"
            ).fetchall()
        except psycopg.Error as error:
            raise OSError(
                f"No se puede leer la base de datos: {nombre}"
            ) from error
    return bool(filas[0]["hay"])


def crear_tablas() -> None:
    """Crea las tablas que falten, todas o ninguna.

    Nunca borra datos.

    Raises:
        OSError: Si no se puede conectar o crear alguna tabla.
        ValueError: Si `URL_DB` está vacía.
    """
    with conectar() as conexion:
        nombre = conexion.info.dbname
        try:
            with conexion.transaction():
                for tabla in TABLAS:
                    conexion.execute(tabla)
        except psycopg.Error as error:
            raise OSError(
                f"No se pueden crear las tablas en la base de datos: {nombre}"
            ) from error


def comprobar_base() -> None:
    """Comprueba la base de datos entera, sin cambiar sus datos.

    Solo se usa al arrancar: cada petición valida únicamente las filas que
    lee (P-53).

    Raises:
        OSError: Si no se puede conectar o leer, por ejemplo porque las
            tablas están bloqueadas o falta el permiso.
        ValueError: Si está dañada, es decir, si no cumple RN-41, o si
            `URL_DB` está vacía.
    """
    with conectar() as conexion:
        nombre = conexion.info.dbname
        danada = f"Base de datos dañada: {nombre}"
        # Así, las dos lecturas de la transacción ven los mismos datos.
        conexion.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        try:
            with conexion.transaction():
                empleados = [
                    leer_empleado(fila)
                    for fila in conexion.execute(SELECT_EMPLEADOS)
                ]
                contratos = [
                    leer_contrato(fila)
                    for fila in conexion.execute(SELECT_CONTRATOS)
                ]
        except ERRORES_DE_CONTENIDO as error:
            raise ValueError(danada) from error
        except psycopg.Error as error:
            raise OSError(
                f"No se puede leer la base de datos: {nombre}"
            ) from error
    # Los ids repetidos y los contratos sin empleado se buscan aquí porque las
    # tablas pueden no tener las restricciones que los impiden (P-57).
    ids = {empleado.id for empleado in empleados}
    ids_contrato = {contrato.id_contrato for contrato in contratos}
    if (
        len(ids) != len(empleados)
        or len(ids_contrato) != len(contratos)
        or any(contrato.id_empleado not in ids for contrato in contratos)
    ):
        raise ValueError(danada)


def leer_empleado(fila: DictRow) -> Empleado:
    """Convierte una fila de la tabla `empleados` en un empleado.

    Args:
        fila: Fila con las columnas de `SELECT_EMPLEADOS`.

    Returns:
        El empleado, validado sin convertir los tipos de sus datos.

    Raises:
        ValueError: Si algún dato no es válido.
    """
    datos = fila | {"cargo": Cargo(fila["cargo"])}
    return Empleado.model_validate(datos, strict=True)


def leer_contrato(fila: DictRow) -> Contrato:
    """Convierte una fila de la tabla `contratos` en un contrato.

    No comprueba si existe su empleado.

    Args:
        fila: Fila con las columnas de `SELECT_CONTRATOS`.

    Returns:
        El contrato, anulado o no, validado como en `leer_empleado`.

    Raises:
        ValueError: Si algún dato no es válido.
    """
    # Pydantic admite un entero como `float`, también con `strict`.
    if type(fila["salario_anual"]) is not float:
        raise ValueError("El salario debe ser un número con decimales")
    datos = fila | {"tipo": TipoContrato(fila["tipo"])}
    return Contrato.model_validate(datos, strict=True)


def consultar(
    sentencia: str, valores: tuple[int | None, ...] = ()
) -> list[DictRow]:
    """Ejecuta una consulta en la base de datos.

    Args:
        sentencia: Sentencia `SELECT`, con un `%s` por cada valor.
        valores: Valores de la consulta, en el mismo orden.

    Returns:
        Las filas encontradas, sin validar.

    Raises:
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
    """
    with conectar() as conexion:
        return conexion.execute(sentencia, valores).fetchall()


def guardar(sentencia: str, valores: dict[str, Any]) -> None:
    """Guarda un cambio en la base de datos, entero o nada.

    Args:
        sentencia: Sentencia `INSERT` o `UPDATE`, con un `%(nombre)s` por
            cada valor.
        valores: Valores del cambio, por su nombre.

    Raises:
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede escribir en la base de datos, también
            si un entero no cabe en un `BIGINT`.
        ValueError: Si el cambio no afecta a ninguna fila.
    """
    # La conexión es distinta de la que lee antes los datos: así, un 404 o un
    # 409 no dependen de que se pueda escribir (P-51). Es una sola sentencia,
    # que PostgreSQL confirma entera o, si hay un error, deshace.
    with conectar() as conexion:
        if conexion.execute(sentencia, valores).rowcount == 0:
            raise ValueError("Los datos que se modifican ya no existen")


def limitar_id(id_buscado: int) -> int | None:
    """Prepara un id para buscarlo en la base de datos.

    Args:
        id_buscado: Id de la petición, que puede ser cualquier entero.

    Returns:
        El mismo id o, si no cabe en un `BIGINT`, `None`.
    """
    # `None` es `NULL`, que no coincide con ninguna fila: el id no existe
    # (HU-17-C2).
    return id_buscado if -(2**63) <= id_buscado < 2**63 else None


def consultar_ids_y_emails() -> list[DictRow]:
    """Lee el id y el email de todos los empleados.

    No valida los demás datos: ni el alta ni la actualización los necesitan
    (P-54).

    Returns:
        Una fila por empleado, con las columnas `id` y `email`.

    Raises:
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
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
    """Da de alta a un empleado activo y lo guarda.

    No comprueba si el email está repetido: lo hace antes quien la llama,
    con `existe_email`.

    Args:
        datos: Datos del alta, ya validados.

    Returns:
        El empleado creado. Su id es el mayor del directorio más 1, o 1 si
        está vacío.

    Raises:
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer o escribir en la base de datos,
            también si el id no cabe en un `BIGINT`. El empleado no queda
            registrado.
        ValueError: Si el id o el email de algún empleado guardado no es
            válido.
    """
    ids = [fila["id"] for fila in consultar_ids_y_emails()]
    empleado = Empleado(
        id=max(ids, default=0) + 1, activo=True, **datos.model_dump()
    )
    guardar(
        "INSERT INTO empleados (id, nombre, email, cargo, activo) "
        "VALUES (%(id)s, %(nombre)s, %(email)s, %(cargo)s, %(activo)s)",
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede escribir en la base de datos. El
            empleado no cambia.
        ValueError: Si el empleado ya no está en la base de datos.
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede escribir en la base de datos. El
            empleado no cambia.
        ValueError: Si el empleado ya no está en la base de datos.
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede escribir en la base de datos. El
            empleado no cambia.
        ValueError: Si el empleado ya no está en la base de datos.
    """
    guardar(
        "UPDATE empleados SET nombre = %(nombre)s, email = %(email)s, "
        "cargo = %(cargo)s, activo = %(activo)s WHERE id = %(id)s",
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
        ValueError: Si el id o el email de algún empleado guardado no es
            válido.
    """
    # Se compara en Python: el resultado de `LOWER` en PostgreSQL depende de
    # la configuración regional de la base de datos.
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
        ValueError: Si el empleado guardado no es válido.
    """
    filas = consultar(
        f"{SELECT_EMPLEADOS} WHERE id = %s", (limitar_id(id_empleado),)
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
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
    """Registra un contrato de un empleado y lo guarda.

    No comprueba si el empleado existe ni si está activo: lo hace antes
    quien la llama.

    Args:
        id_empleado: Id de un empleado del directorio.
        datos: Datos del contrato, ya validados.

    Returns:
        El contrato creado. Su id es el mayor de todos los contratos más 1,
        o 1 si no hay ninguno.

    Raises:
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer o escribir en la base de datos,
            también si el id no cabe en un `BIGINT`. El contrato no queda
            registrado.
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
        "VALUES (%(id_contrato)s, %(id_empleado)s, %(fecha_inicio)s, "
        "%(fecha_fin)s, %(salario_anual)s, %(tipo)s, %(anulado)s)",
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
        ValueError: Si el contrato guardado no es válido.
    """
    filas = consultar(
        f"{SELECT_CONTRATOS} WHERE id_contrato = %s",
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede escribir en la base de datos. El
            contrato no cambia.
        ValueError: Si el contrato ya no está en la base de datos.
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede escribir en la base de datos. El
            contrato no cambia.
        ValueError: Si el contrato ya no está en la base de datos.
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede escribir en la base de datos. El
            contrato no cambia.
        ValueError: Si el contrato ya no está en la base de datos.
    """
    guardar(
        "UPDATE contratos SET fecha_inicio = %(fecha_inicio)s, "
        "fecha_fin = %(fecha_fin)s, salario_anual = %(salario_anual)s, "
        "tipo = %(tipo)s, anulado = %(anulado)s "
        "WHERE id_contrato = %(id_contrato)s",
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
        ValueError: Si algún contrato guardado del empleado no es válido.
    """
    # Se leen todos los suyos antes de filtrar: uno no válido es un error
    # aunque los filtros lo dejen fuera (P-54).
    contratos = [
        leer_contrato(fila)
        for fila in consultar(
            f"{SELECT_CONTRATOS} WHERE id_empleado = %s",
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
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
        OSError: Si no se puede conectar con la base de datos.
        psycopg.Error: Si no se puede leer la base de datos.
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
