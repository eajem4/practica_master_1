from enum import Enum

from pydantic import BaseModel, EmailStr, Field, field_validator


class Cargo(str, Enum):
    desarrollador = "desarrollador"
    analista = "analista"
    manager = "manager"
    soporte = "soporte"


class EmpleadoCrear(BaseModel):
    nombre: str
    email: EmailStr
    cargo: Cargo

    @field_validator("nombre")
    @classmethod
    def recortar_nombre(cls, valor):
        recortado = valor.strip()
        if not recortado:
            raise ValueError("El nombre no puede estar vacío")
        return recortado

    @field_validator("email")
    @classmethod
    def pasar_email_a_minusculas(cls, valor):
        return valor.lower()


class Empleado(BaseModel):
    id: int = Field(gt=0)
    nombre: str
    email: EmailStr
    cargo: Cargo
    activo: bool

    @field_validator("nombre")
    @classmethod
    def comprobar_nombre(cls, valor):
        if not valor.strip():
            raise ValueError("El nombre no puede estar vacío")
        return valor

    @field_validator("email", mode="wrap")
    @classmethod
    def validar_email_sin_transformarlo(cls, valor, validar):
        validar(valor)
        return valor


class FicheroDatos(BaseModel):
    empleados: list[Empleado]
    contratos: list = Field(max_length=0)
