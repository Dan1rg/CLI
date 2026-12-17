from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from schemas import UsuarioCredenciales, LoginResponse 
from security import hashear_password, verificar_password, crear_access_token

app = FastAPI(title="FirstAPI - Auth + HTTP Cats")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

usuarios_db: dict[str, str] = {}

@app.exception_handler(RequestValidationError)
async def manejar_error_validacion(request: Request, exc: RequestValidationError):
    mensajes = [err["msg"].replace("Value error, ", "") for err in exc.errors()]
    return JSONResponse(
        status_code=422,
        content={
            "mensaje": " ".join(mensajes),
            "status_code": 422,
            "cat_image_url": "https://http.cat/422.jpg",
        },
    )

@app.post("/register", status_code=201)
def register(credenciales: UsuarioCredenciales):
    email = credenciales.email.strip().lower()

 if email in usuarios_db:
        return JSONResponse(
            status_code=409,
            content={
                "mensaje": "Ese correo ya está registrado.",
                "status_code": 409,
                "cat_image_url": "https://http.cat/409.jpg",
            },
        )

usuarios_db[email] = hashear_password(credenciales.password)
    return {
        "mensaje": "Usuario registrado correctamente.",
        "status_code": 201,
        "cat_image_url": "https://http.cat/201.jpg",
    }

