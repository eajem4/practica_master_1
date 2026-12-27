import json
from pathlib import Path

from app.models import Empleado, FicheroDatos

RUTA_DB = Path("db/empleados.json")

empleados = {}


def reset():
    empleados.clear()


def cargar():
    if not RUTA_DB.exists():
        empleados.clear()
        return
    try:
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


def guardar(lista_empleados):
    contenido = {
        "empleados": [
            empleado.model_dump(mode="json") for empleado in lista_empleados
        ],
        "contratos": [],
    }
    texto = json.dumps(contenido, ensure_ascii=False, indent=2)
    RUTA_DB.write_text(texto, encoding="utf-8")


def crear_empleado(datos):
    nuevo_id = max(empleados, default=0) + 1
    empleado = Empleado(id=nuevo_id, activo=True, **datos.model_dump())
    guardar([*empleados.values(), empleado])
    empleados[nuevo_id] = empleado
    return empleado


def existe_email(email):
    return any(
        empleado.email.lower() == email.lower()
        for empleado in empleados.values()
    )


def obtener_empleado(id_empleado):
    return empleados.get(id_empleado)
