from pydantic import BaseModel, field_validator


class UsuarioCredenciales(BaseModel):
    email: str
    password: str
    
    @field_validator("password")
    @classmethod
    def validar_password(cls, valor: str) -> str:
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


class LoginResponse(BaseModel):
    mensaje: str
    status_code: int
    cat_image_url: str
    access_token: str
    token_type: str = "bearer"
