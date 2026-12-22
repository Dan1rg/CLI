from pathlib import Path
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
# Utilidad de idioma (lee el header Accept-Language que envía el frontend)
# ---------------------------------------------------------------------------
def _obtener_lang(request: Request | None) -> str:
    if request is None:
        return "es"
    header = request.headers.get("accept-language", "es").lower()
    return "en" if header.startswith("en") else "es"


# ---------------------------------------------------------------------------
# Manejo de errores (todas las respuestas de error conservan el mismo formato)
# ---------------------------------------------------------------------------
def _mensaje_error_validacion(err: dict, lang: str = "es") -> str:
    es_en = lang == "en"
    tipo = err.get("type", "")
    ubicacion = [
        str(parte)
        for parte in err.get("loc", ())
        if parte not in ("body", "query", "path", "header", "cookie")
    ]
    campo = ubicacion[-1].replace("_", " ") if ubicacion else ""
    ctx = err.get("ctx") or {}
    mensaje = str(
        err.get("msg", "Invalid data." if es_en else "Datos inválidos.")
    ).replace("Value error, ", "")

    if tipo == "missing" and campo:
        return (
            f"The field '{campo}' is required."
            if es_en
            else f"El campo '{campo}' es obligatorio."
        )
    if tipo == "string_too_short" and campo:
        return (
            f"The field '{campo}' must be at least {ctx.get('min_length')} characters long."
            if es_en
            else f"El campo '{campo}' debe tener al menos {ctx.get('min_length')} caracteres."
        )
    if tipo == "string_too_long" and campo:
        return (
            f"The field '{campo}' must be at most {ctx.get('max_length')} characters long."
            if es_en
            else f"El campo '{campo}' debe tener como máximo {ctx.get('max_length')} caracteres."
        )
    if tipo in ("greater_than_equal", "greater_than") and campo:
        limite = ctx.get("ge", ctx.get("gt"))
        return (
            f"The field '{campo}' must be greater than or equal to {limite}."
            if es_en
            else f"El campo '{campo}' debe ser mayor o igual a {limite}."
        )
    if tipo in ("less_than_equal", "less_than") and campo:
        limite = ctx.get("le", ctx.get("lt"))
        return (
            f"The field '{campo}' must be less than or equal to {limite}."
            if es_en
            else f"El campo '{campo}' debe ser menor o igual a {limite}."
        )

    return mensaje


@app.exception_handler(RequestValidationError)
async def manejar_error_validacion(request: Request, exc: RequestValidationError):
    lang = _obtener_lang(request)
    mensajes = list(dict.fromkeys(_mensaje_error_validacion(err, lang) for err in exc.errors()))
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
    es_en = _obtener_lang(request) == "en"
    detalle = (
        exc.detail
        if isinstance(exc.detail, str)
        else ("An error occurred with the request." if es_en else "Ocurrió un error en la solicitud.")
    )
    if detalle == "Not Found":
        detalle = "Resource not found." if es_en else "Recurso no encontrado."
    elif detalle == "Method Not Allowed":
        detalle = "Method not allowed." if es_en else "Método no permitido."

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
    request: Request,
    credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
) -> dict:
    """Valida el token JWT enviado en 'Authorization: Bearer <token>'."""
    es_en = _obtener_lang(request) == "en"

    if credenciales is None or credenciales.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail=(
                "You must sign in to access this resource."
                if es_en
                else "Debes iniciar sesión para acceder a este recurso."
            ),
            headers={"WWW-Authenticate": "Bearer"},
        )

    lang = _obtener_lang(request)
    payload = decodificar_access_token(credenciales.credentials, lang=lang)
    email = payload.get("sub")
    usuario = usuarios_db.get(email) if isinstance(email, str) else None

    if usuario is None:
        raise HTTPException(
            status_code=401,
            detail=(
                "Your session is no longer valid. Please sign in again."
                if es_en
                else "La sesión ya no es válida. Inicia sesión nuevamente."
            ),
            headers={"WWW-Authenticate": "Bearer"},
        )

    return usuario


@app.post("/register", status_code=201)
def register(datos: UsuarioRegistro, request: Request):
    es_en = _obtener_lang(request) == "en"

    if datos.email in usuarios_db:
        raise HTTPException(
            status_code=409,
            detail=(
                "That email is already registered."
                if es_en
                else "Ese correo ya está registrado."
            ),
        )

    usuarios_db[datos.email] = {
        "nombre": datos.nombre,
        "apellido": datos.apellido,
        "email": datos.email,
        "password_hash": hashear_password(datos.password),
    }

    return {
        "mensaje": (
            "User registered successfully."
            if es_en
            else "Usuario registrado correctamente."
        ),
        "status_code": 201,
        "cat_image_url": "https://http.cat/201.jpg",
    }


@app.post("/login", response_model=LoginResponse)
def login(credenciales: UsuarioLogin, request: Request):
    es_en = _obtener_lang(request) == "en"
    usuario = usuarios_db.get(credenciales.email)

    if not usuario or not verificar_password(credenciales.password, usuario["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail=(
                "Incorrect email or password."
                if es_en
                else "Correo o contraseña incorrectos."
            ),
        )

    token = crear_access_token({"sub": usuario["email"]})
    return LoginResponse(
        mensaje="Login successful." if es_en else "Inicio de sesión exitoso.",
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
    request: Request,
    limite: int = Query(default=12, ge=1, le=50),
    usuario_actual: dict = Depends(obtener_usuario_actual),
):
    lang = _obtener_lang(request)
    total, razas = await listar_razas(limite, lang=lang)
    return ListaRazasResponse(
        total=total,
        resultados=[RazaGato.model_validate(raza) for raza in razas],
    )


@app.get("/cats/search", response_model=BusquedaRazasResponse)
async def buscar_gatos(
    request: Request,
    q: str = Query(
        min_length=2,
        max_length=60,
        description="Nombre, origen, temperamento o palabra clave de la raza",
    ),
    limite: int = Query(default=12, ge=1, le=50),
    usuario_actual: dict = Depends(obtener_usuario_actual),
):
    lang = _obtener_lang(request)
    es_en = lang == "en"
    consulta = " ".join(q.split())
    if len(consulta) < 2:
        raise HTTPException(
            status_code=422,
            detail=(
                "The search term must be at least 2 characters long."
                if es_en
                else "El término de búsqueda debe tener al menos 2 caracteres."
            ),
        )
    if not any(caracter.isalnum() for caracter in consulta):
        raise HTTPException(
            status_code=422,
            detail=(
                "The search must include at least one letter or number."
                if es_en
                else "La búsqueda debe incluir al menos una letra o un número."
            ),
        )

    total, razas = await buscar_razas(consulta, limite, lang=lang)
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