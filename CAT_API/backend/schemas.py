from pydantic import BaseModel, field_validator


class UsuarioCredenciales(BaseModel):
    email: str
    password: str
