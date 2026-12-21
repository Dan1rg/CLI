from pathlib import Path
from core.security import create_token, verify_token
from schemas.schemas import UserCreate, UserLogin
from servicios.cat_api import search_cats
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException


from CAT_API.backend.servicios.cat_api import ErrorCatAPI, buscar_razas, listar_razas
from CAT_API.backend.schemas.schemas import (
    BusquedaRazasResponse,
    ListaRazasResponse,
    LoginResponse,
    RazaGato,
    UsuarioLogin,
    UsuarioPublico,
    UsuarioRegistro,
)
from CAT_API.backend.core.security import (
    crear_access_token,
    decodificar_access_token,
    hashear_password,
    verificar_password,
)

app = FastAPI(title="FirstAPI - Auth + The Cat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base de datos en memoria: {email: {nombre, apellido, email, password_hash}}
usuarios_db: dict[str, dict[str, str]] = {}

esquema_bearer = HTTPBearer(auto_error=False)


# ---------------------------------------------------------------------------
# Manejo de errores (todas las respuestas de error conservan el mismo formato)
# ---------------------------------------------------------------------------
def _mensaje_error_validacion(err: dict) -> str:
    tipo = err.get("type", "")
    ubicacion = [
        str(parte)
        for parte in err.get("loc", ())
        if parte not in ("body", "query", "path", "header", "cookie")
    ]
    campo = ubicacion[-1].replace("_", " ") if ubicacion else ""
    ctx = err.get("ctx") or {}
    mensaje = str(err.get("msg", "Datos inválidos.")).replace("Value error, ", "")

    if tipo == "missing" and campo:
        return f"El campo '{campo}' es obligatorio."
    if tipo == "string_too_short" and campo:
        return f"El campo '{campo}' debe tener al menos {ctx.get('min_length')} caracteres."
    if tipo == "string_too_long" and campo:
        return f"El campo '{campo}' debe tener como máximo {ctx.get('max_length')} caracteres."
    if tipo in ("greater_than_equal", "greater_than") and campo:
        limite = ctx.get("ge", ctx.get("gt"))
        return f"El campo '{campo}' debe ser mayor o igual a {limite}."
    if tipo in ("less_than_equal", "less_than") and campo:
        limite = ctx.get("le", ctx.get("lt"))
        return f"El campo '{campo}' debe ser menor o igual a {limite}."

    return mensaje


@app.exception_handler(RequestValidationError)
async def manejar_error_validacion(request: Request, exc: RequestValidationError):
    mensajes = list(dict.fromkeys(_mensaje_error_validacion(err) for err in exc.errors()))
    return JSONResponse(
        status_code=422,
        content={
            "mensaje": " ".join(mensajes),
            "status_code": 422,
            "cat_image_url": "https://http.cat/422.jpg",
        },
    )


@app.exception_handler(StarletteHTTPException)
async def manejar_error_http(request: Request, exc: StarletteHTTPException):
    detalle = exc.detail if isinstance(exc.detail, str) else "Ocurrió un error en la solicitud."
    if detalle == "Not Found":
        detalle = "Recurso no encontrado."
    elif detalle == "Method Not Allowed":
        detalle = "Método no permitido."

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "mensaje": detalle,
            "status_code": exc.status_code,
            "cat_image_url": f"https://http.cat/{exc.status_code}.jpg",
        },
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(ErrorCatAPI)
async def manejar_error_cat_api(request: Request, exc: ErrorCatAPI):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "mensaje": str(exc),
            "status_code": exc.status_code,
            "cat_image_url": f"https://http.cat/{exc.status_code}.jpg",
        },
    )


# ---------------------------------------------------------------------------
# Autenticación
# ---------------------------------------------------------------------------
def obtener_usuario_actual(
    credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
) -> dict:
    """Valida el token JWT enviado en 'Authorization: Bearer <token>'."""
    if credenciales is None or credenciales.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Debes iniciar sesión para acceder a este recurso.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decodificar_access_token(credenciales.credentials)
    email = payload.get("sub")
    usuario = usuarios_db.get(email) if isinstance(email, str) else None

    if usuario is None:
        raise HTTPException(
            status_code=401,
            detail="La sesión ya no es válida. Inicia sesión nuevamente.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return usuario


@app.post("/register", status_code=201)
def register(datos: UsuarioRegistro):
    if datos.email in usuarios_db:
        raise HTTPException(status_code=409, detail="Ese correo ya está registrado.")

    usuarios_db[datos.email] = {
        "nombre": datos.nombre,
        "apellido": datos.apellido,
        "email": datos.email,
        "password_hash": hashear_password(datos.password),
    }

    return {
        "mensaje": "Usuario registrado correctamente.",
        "status_code": 201,
        "cat_image_url": "https://http.cat/201.jpg",
    }


@app.post("/login", response_model=LoginResponse)
def login(credenciales: UsuarioLogin):
    usuario = usuarios_db.get(credenciales.email)

    if not usuario or not verificar_password(credenciales.password, usuario["password_hash"]):
        raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos.")

    token = crear_access_token({"sub": usuario["email"]})
    return LoginResponse(
        mensaje="Inicio de sesión exitoso.",
        status_code=200,
        cat_image_url="https://http.cat/200.jpg",
        access_token=token,
        usuario=UsuarioPublico(
            nombre=usuario["nombre"],
            apellido=usuario["apellido"],
            email=usuario["email"],
        ),
    )


@app.get("/auth/me", response_model=UsuarioPublico)
def perfil(usuario_actual: dict = Depends(obtener_usuario_actual)):
    return UsuarioPublico(
        nombre=usuario_actual["nombre"],
        apellido=usuario_actual["apellido"],
        email=usuario_actual["email"],
    )


# ---------------------------------------------------------------------------
# The Cat API: catálogo y buscador en tiempo real (rutas protegidas)
# ---------------------------------------------------------------------------
@app.get("/cats/breeds", response_model=ListaRazasResponse)
async def catalogo_de_razas(
    limite: int = Query(default=12, ge=1, le=50),
    usuario_actual: dict = Depends(obtener_usuario_actual),
):
    total, razas = await listar_razas(limite)
    return ListaRazasResponse(
        total=total,
        resultados=[RazaGato.model_validate(raza) for raza in razas],
    )


@app.get("/cats/search", response_model=BusquedaRazasResponse)
async def buscar_gatos(
    q: str = Query(
        min_length=2,
        max_length=60,
        description="Nombre, origen, temperamento o palabra clave de la raza",
    ),
    limite: int = Query(default=12, ge=1, le=50),
    usuario_actual: dict = Depends(obtener_usuario_actual),
):
    consulta = " ".join(q.split())
    if len(consulta) < 2:
        raise HTTPException(
            status_code=422,
            detail="El término de búsqueda debe tener al menos 2 caracteres.",
        )
    if not any(caracter.isalnum() for caracter in consulta):
        raise HTTPException(
            status_code=422,
            detail="La búsqueda debe incluir al menos una letra o un número.",
        )

    total, razas = await buscar_razas(consulta, limite)
    return BusquedaRazasResponse(
        consulta=consulta,
        total=total,
        resultados=[RazaGato.model_validate(raza) for raza in razas],
    )


# ---------------------------------------------------------------------------
# Frontend estático (http://127.0.0.1:8000/ sirve CAT_API/frontend/index.html)
# ---------------------------------------------------------------------------
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
