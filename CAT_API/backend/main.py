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
