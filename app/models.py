"""Modelos de datos de empleados y contratos y del fichero JSON."""

import re
import unicodedata
from datetime import date
from enum import Enum
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StrictBool,
    ValidationInfo,
    ValidatorFunctionWrapHandler,
    field_validator,
    validate_email,
)


def es_codificable(texto: str) -> bool:
    """Indica si un texto se puede codificar en UTF-8.

    Args:
        texto: Texto que se comprueba.

    Returns:
        `False` si contiene sustitutos sueltos, como `\\ud800`.
    """
    try:
        texto.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def normalizar_nombre(texto: str) -> str:
    """Prepara un texto para comparar nombres sin tildes ni mayúsculas.

    Separa cada letra de sus signos, quita los signos y pliega las
    mayúsculas (RN-33). Así, `Ñ` equivale a `n`, y `ß`, a `ss`. El
    espaciado no cambia.

    Args:
        texto: Nombre de un empleado o texto que se busca.

    Returns:
        El texto preparado, que solo sirve para comparar.
    """
    sin_signos = "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )
    return sin_signos.casefold()


class Cargo(str, Enum):
    """Puestos que puede ocupar un empleado."""

    desarrollador = "desarrollador"
    analista = "analista"
    manager = "manager"
    soporte = "soporte"


class EmpleadoCrear(BaseModel):
    """Datos necesarios para dar de alta a un empleado."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nombre": "Ana López",
                "email": "ana@empresa.com",
                "cargo": "desarrollador",
            }
        }
    )

    nombre: str = Field(
        description="Nombre; se guarda sin espaciado al principio ni al final"
    )
    email: EmailStr = Field(
        description="Correo electrónico único; se guarda en minúsculas"
    )
    cargo: Cargo = Field(description="Puesto del empleado")

    @field_validator("nombre", "email", "cargo", mode="before")
    @classmethod
    def rechazar_texto_no_codificable(cls, valor: Any) -> Any:
        """Rechaza el texto que no se puede codificar en UTF-8.

        Se ejecuta antes que las demás validaciones (`mode="before"`) para
        revisar el texto tal como se recibe: `EmailStr` podría descartar
        la parte no codificable y aceptar el resto (RN-12).

        Args:
            valor: Valor recibido en la petición, de cualquier tipo.

        Returns:
            El mismo valor, sin cambios.

        Raises:
            ValueError: Si es un texto no codificable en UTF-8.
        """
        if isinstance(valor, str) and not es_codificable(valor):
            raise ValueError("El texto no se puede codificar en UTF-8")
        return valor

    @field_validator("nombre")
    @classmethod
    def recortar_nombre(cls, valor: str) -> str:
        """Quita el espaciado del principio y del final del nombre.

        Args:
            valor: Nombre recibido en la petición.

        Returns:
            El nombre recortado; el espaciado interior no cambia.

        Raises:
            ValueError: Si el nombre queda vacío al recortarlo.
        """
        recortado = valor.strip()
        if not recortado:
            raise ValueError("El nombre no puede estar vacío")
        return recortado

    @field_validator("email")
    @classmethod
    def pasar_email_a_minusculas(cls, valor: str) -> str:
        """Pasa el email entero a minúsculas, no solo el dominio.

        Args:
            valor: Email ya validado por `EmailStr`.

        Returns:
            El email en minúsculas.

        Raises:
            ValueError: Si en minúsculas deja de ser un email válido.
        """
        minusculas = valor.lower()
        # Se valida otra vez: algunas letras, como "İ", ocupan más bytes en
        # minúscula y el email puede superar la longitud máxima (RN-02).
        validate_email(minusculas)
        return minusculas


class EmpleadoActualizar(EmpleadoCrear):
    """Datos que sustituyen a los de un empleado, todos obligatorios.

    El nombre, el email y el cargo se validan igual que en el alta.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nombre": "Ana López",
                "email": "ana@empresa.com",
                "cargo": "manager",
                "activo": True,
            }
        }
    )

    # `StrictBool`: solo `true` o `false`, sin convertir "true" o 1 (P-29).
    activo: StrictBool = Field(
        description="`true` para dejarlo activo, `false` para darlo de baja"
    )


class Empleado(BaseModel):
    """Empleado registrado en el directorio, activo o de baja."""

    id: int = Field(gt=0, description="Identificador que asigna el sistema")
    nombre: str = Field(description="Nombre del empleado")
    email: EmailStr = Field(description="Correo electrónico")
    cargo: Cargo = Field(description="Puesto del empleado")
    activo: bool = Field(
        description="`true` si está activo, `false` si está de baja"
    )

    @field_validator("nombre")
    @classmethod
    def comprobar_nombre(cls, valor: str) -> str:
        """Comprueba que el nombre no está vacío, sin recortarlo.

        Args:
            valor: Nombre del empleado.

        Returns:
            El mismo nombre, sin cambios.

        Raises:
            ValueError: Si el nombre está vacío o solo tiene espaciado.
        """
        if not valor.strip():
            raise ValueError("El nombre no puede estar vacío")
        return valor

    @field_validator("email", mode="wrap")
    @classmethod
    def validar_email_sin_transformarlo(
        cls, valor: Any, validar: ValidatorFunctionWrapHandler
    ) -> Any:
        """Valida el email, pero conserva el texto original.

        `EmailStr` puede devolver un texto distinto del recibido. Al cargar
        el fichero solo debe decidir si el email es válido (P-08), así que
        se descarta lo que devuelve.

        Args:
            valor: Email tal como se ha recibido.
            validar: Validación de `EmailStr`, que lanza un error si el
                email no es válido.

        Returns:
            El mismo email, sin cambios.
        """
        validar(valor)
        return valor


class FiltrosEmpleados(BaseModel):
    """Filtros opcionales del listado de empleados.

    Un filtro que no se envía vale `None` y no se aplica.
    """

    # `forbid`: un parámetro desconocido se rechaza con 422 (P-26).
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "cargo": "desarrollador",
                "activo": True,
                "nombre": "lopez",
            }
        },
    )

    cargo: Cargo | None = Field(
        default=None,
        description="Solo los empleados con ese cargo, activos y de baja",
    )
    activo: bool | None = Field(
        default=None,
        description="`true`: solo los activos; `false`: solo los de baja",
    )
    nombre: str | None = Field(
        default=None,
        description=(
            "Solo los empleados cuyo nombre contiene este texto, sin "
            "distinguir mayúsculas ni tildes"
        ),
    )

    @field_validator("nombre")
    @classmethod
    def preparar_nombre(cls, valor: str) -> str:
        """Prepara el texto que se busca para compararlo con los nombres.

        No se ejecuta si el filtro no se envía.

        Args:
            valor: Texto recibido en la consulta.

        Returns:
            El texto normalizado con `normalizar_nombre` y sin espaciado al
            principio ni al final.

        Raises:
            ValueError: Si no queda nada, porque el texto está vacío o solo
                tiene espaciado y signos sueltos.
        """
        buscado = normalizar_nombre(valor).strip()
        if not buscado:
            raise ValueError("El nombre que se busca no puede estar vacío")
        return buscado


class TipoContrato(str, Enum):
    """Tipos de contrato laboral."""

    indefinido = "indefinido"
    temporal = "temporal"
    practicas = "prácticas"


class ContratoCrear(BaseModel):
    """Datos necesarios para registrar o corregir un contrato."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "fecha_inicio": "2026-01-01",
                "fecha_fin": "2026-06-30",
                "salario_anual": 24000.5,
                "tipo": "temporal",
            }
        }
    )

    # No reordenar: Pydantic valida los campos en este orden y el validador
    # de `fecha_fin` usa los valores ya validados de `fecha_inicio` y `tipo`.
    fecha_inicio: date = Field(
        description="Primer día del contrato, como `AAAA-MM-DD`"
    )
    # `strict`: solo números, sin convertir "24000.5" o `true` (P-35).
    salario_anual: float = Field(
        strict=True,
        gt=0,
        allow_inf_nan=False,
        description="Salario anual, mayor que 0",
    )
    tipo: TipoContrato = Field(description="Tipo de contrato")
    # `validate_default`: sin él, el validador no se ejecutaría al faltar
    # `fecha_fin` y no se detectaría que el tipo la exige (RN-22).
    fecha_fin: date | None = Field(
        default=None,
        validate_default=True,
        description=(
            "Último día del contrato, como `AAAA-MM-DD`; obligatorio si el "
            "tipo es `temporal` o `prácticas`"
        ),
    )

    @field_validator("fecha_inicio", "fecha_fin", mode="before")
    @classmethod
    def leer_fecha(cls, valor: Any) -> date | None:
        """Convierte en fecha un texto con el formato `AAAA-MM-DD`.

        Args:
            valor: Valor recibido, de cualquier tipo.

        Returns:
            La fecha, o `None` si el valor es `None`. Un valor que ya es
            una fecha no cambia.

        Raises:
            ValueError: Si no es un texto con ese formato o la fecha no
                existe.
        """
        if valor is None or isinstance(valor, date):
            return valor
        # Se comprueba a mano porque Pydantic aceptaría también números y
        # fechas con hora (P-34), y `fromisoformat`, otros formatos ISO.
        if not isinstance(valor, str) or not re.fullmatch(
            "[0-9]{4}-[0-9]{2}-[0-9]{2}", valor
        ):
            raise ValueError("La fecha debe ser un texto AAAA-MM-DD")
        return date.fromisoformat(valor)

    @field_validator("fecha_fin")
    @classmethod
    def comprobar_fecha_fin(
        cls, valor: date | None, info: ValidationInfo
    ) -> date | None:
        """Comprueba la fecha de fin con el tipo y la fecha de inicio.

        Si el tipo o la fecha de inicio no son válidos, no se compara con
        ellos: ya tienen su propio error.

        Args:
            valor: Fecha de fin, o `None` si no tiene.
            info: Contiene los campos ya validados.

        Returns:
            La misma fecha de fin, sin cambios.

        Raises:
            ValueError: Si falta y el tipo la exige, o si es anterior a la
                fecha de inicio.
        """
        tipo = info.data.get("tipo")
        inicio = info.data.get("fecha_inicio")
        if valor is None:
            if tipo in (TipoContrato.temporal, TipoContrato.practicas):
                raise ValueError(
                    "La fecha de fin es obligatoria con este tipo de contrato"
                )
        elif inicio is not None and valor < inicio:
            raise ValueError(
                "La fecha de fin no puede ser anterior a la de inicio"
            )
        return valor


class Contrato(ContratoCrear):
    """Contrato registrado de un empleado del directorio, anulado o no."""

    # Ejemplo propio: si no, heredaría el de `ContratoCrear`, sin los ids.
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id_contrato": 1,
                "id_empleado": 1,
                "fecha_inicio": "2026-01-01",
                "fecha_fin": "2026-06-30",
                "salario_anual": 24000.5,
                "tipo": "temporal",
            }
        }
    )

    id_contrato: int = Field(
        gt=0, description="Identificador que asigna el sistema"
    )
    id_empleado: int = Field(description="Id del empleado contratado")
    # `exclude_if`: un contrato sin anular conserva sus seis campos, sin
    # `anulado`, en las respuestas y en el fichero de datos (RN-27).
    anulado: bool = Field(
        default=False,
        exclude_if=lambda valor: not valor,
        description="`true` si está anulado; si no lo está, no aparece",
    )


class FiltrosContratos(BaseModel):
    """Filtros opcionales del listado de contratos de un empleado.

    Si no se envía `vencidos`, vale `None` y no se aplica. Si no se envía
    `anulados`, vale `False` y los anulados no aparecen.
    """

    # `forbid`: un parámetro desconocido se rechaza con 422 (RN-29).
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"example": {"vencidos": True, "anulados": False}},
    )

    vencidos: bool | None = Field(
        default=None,
        description=(
            "`true`: solo los que terminaron antes de hoy; `false`: solo "
            "los demás, también los que no tienen fecha de fin"
        ),
    )
    anulados: bool = Field(
        default=False,
        description="`true`: solo los anulados; `false`: solo los demás",
    )


class FiltrosFinContratos(BaseModel):
    """Filtros del listado de contratos que terminan entre dos fechas.

    Las dos fechas son obligatorias y pueden ser la misma. Si no se envía
    `anulados`, vale `False` y los anulados no aparecen.
    """

    # `forbid`: un parámetro desconocido se rechaza con 422 (RN-31).
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {"fin_desde": "2026-06-01", "fin_hasta": "2026-07-31"}
        },
    )

    # No reordenar: el validador de `fin_hasta` usa el valor ya validado de
    # `fin_desde`.
    fin_desde: date = Field(
        description="Primera fecha de fin que se busca, como `AAAA-MM-DD`"
    )
    fin_hasta: date = Field(
        description=(
            "Última fecha de fin que se busca, como `AAAA-MM-DD`; igual o "
            "posterior a `fin_desde`"
        )
    )
    anulados: bool = Field(
        default=False,
        description="`true`: solo los anulados; `false`: solo los demás",
    )

    @field_validator("fin_desde", "fin_hasta", mode="before")
    @classmethod
    def leer_fecha(cls, valor: Any) -> date | None:
        """Convierte en fecha un texto con el formato `AAAA-MM-DD`.

        Admite lo mismo que las fechas de un contrato (P-34).

        Args:
            valor: Valor recibido en la consulta.

        Returns:
            Lo que devuelve `ContratoCrear.leer_fecha`.

        Raises:
            ValueError: Si no es un texto con ese formato o la fecha no
                existe.
        """
        return ContratoCrear.leer_fecha(valor)

    @field_validator("fin_hasta")
    @classmethod
    def comprobar_fin_hasta(cls, valor: date, info: ValidationInfo) -> date:
        """Comprueba que `fin_hasta` no es anterior a `fin_desde`.

        Si `fin_desde` falta o no es válida, no se compara con ella: ya
        tiene su propio error (P-43).

        Args:
            valor: Última fecha de fin que se busca.
            info: Contiene los campos ya validados.

        Returns:
            La misma fecha, sin cambios.

        Raises:
            ValueError: Si es anterior a `fin_desde`.
        """
        desde = info.data.get("fin_desde")
        if desde is not None and valor < desde:
            raise ValueError("`fin_hasta` no puede ser anterior a `fin_desde`")
        return valor


class Solape(BaseModel):
    """Pareja de contratos sin anular de un empleado que se solapan.

    No se guarda: se calcula en cada consulta.
    """

    id_empleado: int = Field(description="Empleado de los dos contratos")
    id_contrato_menor: int = Field(
        description="Contrato de la pareja con el id más bajo"
    )
    id_contrato_mayor: int = Field(description="El otro contrato")
    primer_dia: date = Field(description="Primer día en común")
    ultimo_dia: date | None = Field(
        description=(
            "Último día en común; `null` si ninguno de los dos contratos "
            "tiene fecha de fin"
        )
    )


class SinFiltros(BaseModel):
    """Consulta que no admite ningún parámetro."""

    # Un modelo vacío con `forbid` rechaza con 422 cualquier parámetro
    # (RN-34). Sin él, FastAPI ignoraría los que no conoce.
    model_config = ConfigDict(extra="forbid")


class FicheroDatos(BaseModel):
    """Contenido del fichero de datos."""

    empleados: list[Empleado] = Field(
        description="Empleados del directorio, activos y de baja"
    )
    contratos: list[Contrato] = Field(
        description="Contratos laborales de esos empleados"
    )
