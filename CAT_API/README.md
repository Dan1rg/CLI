# Cat API · Autenticación + Buscador de razas (Sección del Martes)

Aplicación web con registro e inicio de sesión (FastAPI + JWT) y una vista
principal post-login que consume **The Cat API** e incluye un **buscador
funcional en tiempo real**.

La pantalla de inicio de sesión incorpora un slideshow decorativo con fotos
reales de razas de The Cat API (Persa, Korat, Dragon Li, Van turco, Somalí y
Bobtail de las Kuriles), con transiciones suaves entre imágenes y sus datos de
origen. En móvil se muestra como banner superior y respeta la preferencia
`prefers-reduced-motion`.

Tras iniciar sesión, la vista principal abre con una portada (hero) de pantalla
completa en tonos ciruela, naranja y crema: titular, descripción del proyecto,
botones de acción, una foto de gato destacada con burbujas gatunas («¡Miau!»,
«Miau miau~», «Prrr…») e indicador para deslizar. El buscador en tiempo real y
el catálogo de razas quedan debajo y aparecen al hacer scroll, en un panel
ciruela y tarjetas crema que retoman la paleta, la tipografía Fraunces y las
proporciones del hero.

## Estructura

```
CAT_API/
├── backend/
│   ├── main.py          # Rutas: auth, catálogo de razas y búsqueda
│   ├── schemas.py       # Validaciones con Pydantic (registro, login, razas)
│   ├── security.py      # Hash bcrypt + creación/validación de JWT
│   ├── cat_api.py       # Cliente de The Cat API, caché y lógica de búsqueda
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── index.html       # Login, registro y vista principal con el buscador
└── index.html           # Copia idéntica de frontend/index.html
```

## Cómo ejecutar

```bash
cd CAT_API/backend
python3 -m venv venv
source venv/bin/activate          # En Windows: venv\Scripts\activate
pip install -r requirements.txt

# Opcional: crear .env a partir de .env.example
cp .env.example .env

uvicorn main:app --reload
```

> En algunos sistemas el comando es `python3` en lugar de `python`. Si
> `python3 -m venv venv` falla por falta de `ensurepip`, instala primero
> `python3-venv` (y `python3-full` en Debian/Ubuntu).

Luego abre **http://127.0.0.1:8000/** en el navegador: FastAPI sirve el
frontend y la API en el mismo origen. La documentación interactiva queda en
http://127.0.0.1:8000/docs.

> También puedes abrir `CAT_API/frontend/index.html` directamente o con
> `python -m http.server`; en ese caso el frontend apunta a
> `http://127.0.0.1:8000`. Se puede sobreescribir con `?api=http://host:puerto`.

## Endpoints

| Método | Ruta | Auth | Descripción |
| ------ | ---- | ---- | ----------- |
| POST | `/register` | No | Registro: `nombre`, `apellido`, `email`, `password`, `confirmar_password`. Valida campos, contraseña fuerte, coincidencia y correo no duplicado (409). |
| POST | `/login` | No | Login: `email`, `password`. Devuelve JWT (`access_token`) y datos del usuario. |
| GET | `/auth/me` | Bearer | Devuelve el usuario autenticado (se usa para restaurar la sesión). |
| GET | `/cats/breeds?limite=12` | Bearer | Catálogo inicial de razas desde The Cat API. |
| GET | `/cats/search?q=siamés&limite=12` | Bearer | **Buscador**: razas que coinciden con la consulta (mín. 2 caracteres, máx. 60). |

Todas las rutas `/cats/*` exigen `Authorization: Bearer <token>`. Los errores
mantienen el formato `{ "mensaje", "status_code", "cat_image_url" }`.

## Buscador funcional (en tiempo real)

1. El usuario inicia sesión y entra a la vista principal.
2. Al cargar se muestran 12 razas destacadas (`GET /cats/breeds`).
3. Al escribir en la barra de búsqueda, el frontend aplica un *debounce* de
   250 ms y consulta `GET /cats/search?q=...` cancelando la petición anterior
   (`AbortController`) para evitar respuestas fuera de orden.
4. El backend consulta The Cat API (`/v1/breeds`), mantiene el catálogo en
   caché 10 minutos y filtra en tiempo real por **nombre, nombres alternativos,
   origen, temperamento, grupo, descripción y esperanza de vida**, con ranking
   (nombre > origen > temperamento > descripción).
5. La búsqueda entiende alias en español y sin tildes: `Siamés`, `Persa`,
   `Egipto`, `Rusia`, `Juguetón`, `Sin pelo`, `Maine Coon`, `pelo corto`, etc.
6. La interfaz muestra spinner, resumen de coincidencias, estado vacío,
   estado de error con botón de reintento y tarjetas con imagen, origen,
   temperamento, descripción y datos de la raza. Las razas sin foto en The Cat
   API muestran un marcador con el mensaje «No hay imagen descriptiva disponible».

Ejemplos para probar:

| Consulta | Resultado esperado |
| -------- | ------------------ |
| `Siamés` / `siam` | Siamese (primero), Balinese, Thai… |
| `Persa` | Persian (primero) y razas relacionadas |
| `Egipto` | Egyptian Mau, Abyssinian, Chausie |
| `Juguetón` | Razas con temperamento *Playful* |
| `Sin pelo` | Sphynx, Donskoy, Bambino… |
| `Maine Coon` | Maine Coon |
| `xyzxyz` | Estado «Sin resultados» |

## Notas

- `SECRET_KEY` y `CAT_API_KEY` se leen desde `.env` (o variables de entorno).
  Por defecto se usa `DEMO-API-KEY` para The Cat API.
- Los usuarios se almacenan en memoria (`usuarios_db`), igual que en la base
  original: al reiniciar el servidor hay que registrarse de nuevo.
