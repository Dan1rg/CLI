import re

from pydantic import BaseModel, ValidationInfo, field_validator, model_validator
from typing import Optional

_PATRON_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
_PATRON_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]+$")


def _validar_password_fuerte(valor: str) -> str:
    """Valida que la contraseña cumpla las reglas de seguridad del registro."""
    if len(valor.encode("utf-8")) > 72:
        raise ValueError("La contraseña no puede superar los 72 caracteres.")

    errores = []

    if len(valor) < 8:
        errores.append("tener mínimo 8 caracteres")
    if not any(c.isupper() for c in valor):
        errores.append("incluir una mayúscula")
    if not any(c.islower() for c in valor):
        errores.append("incluir una minúscula")
    if not any(c.isdigit() for c in valor):
        errores.append("incluir un número")
    if not any(not c.isalnum() and not c.isspace() for c in valor):
        errores.append("incluir un signo especial")
    if any(c.isspace() for c in valor):
        errores.append("no tener espacios")

    if errores:
        raise ValueError(f"La contraseña debe: {', '.join(errores)}.")

    return valor


def _normalizar_email(valor: str) -> str:
    return valor.strip().lower()


class UsuarioRegistro(BaseModel):
    nombre: str
    apellido: str
    email: str
    password: str
    confirmar_password: str

    @field_validator("nombre", "apellido")
    @classmethod
    def validar_nombre(cls, valor: str, info: ValidationInfo) -> str:
        etiqueta = "El nombre" if info.field_name == "nombre" else "El apellido"
        limpio = " ".join(valor.split())

        if len(limpio) < 2:
            raise ValueError(f"{etiqueta} debe tener al menos 2 caracteres.")
        if len(limpio) > 60:
            raise ValueError(f"{etiqueta} no puede superar los 60 caracteres.")
        if not _PATRON_NOMBRE.fullmatch(limpio):
            raise ValueError(f"{etiqueta} solo puede contener letras y espacios.")

        return limpio

    @field_validator("email")
    @classmethod
    def validar_email(cls, valor: str) -> str:
        limpio = _normalizar_email(valor)

        if len(limpio) > 120:
            raise ValueError("El correo electrónico no puede superar los 120 caracteres.")
        if not _PATRON_EMAIL.fullmatch(limpio):
            raise ValueError("El correo electrónico no tiene un formato válido.")

        return limpio

    @field_validator("password")
    @classmethod
    def validar_password(cls, valor: str) -> str:
        return _validar_password_fuerte(valor)

    @model_validator(mode="after")
    def validar_coincidencia(self) -> "UsuarioRegistro":
        if self.password != self.confirmar_password:
            raise ValueError("Las contraseñas no coinciden.")
        return self


class UsuarioLogin(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, valor: str) -> str:
        limpio = _normalizar_email(valor)
        if not limpio:
            raise ValueError("El correo electrónico es obligatorio.")
        return limpio

    @field_validator("password")
    @classmethod
    def validar_password_no_vacia(cls, valor: str) -> str:
        if not valor:
            raise ValueError("La contraseña es obligatoria.")
        return valor


class UsuarioPublico(BaseModel):
    nombre: str
    apellido: str
    email: str


class LoginResponse(BaseModel):
    mensaje: str
    status_code: int
    cat_image_url: str
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioPublico


class RazaGato(BaseModel):
    id: str
    nombre: str
    origen: str
    temperamento: str
    descripcion: str
    esperanza_vida: str
    grupo: str
    peso_metrico: Optional[str] = None
    imagen_url: Optional[str] = None
    wikipedia_url: Optional[str] = None


class ListaRazasResponse(BaseModel):
    total: int
    fuente: str = "The Cat API (thecatapi.com)"
    resultados: list[RazaGato]


class BusquedaRazasResponse(BaseModel):
    consulta: str
    total: int
    fuente: str = "The Cat API (thecatapi.com)"
    resultados: list[RazaGato]
