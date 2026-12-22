"""Integración con The Cat API (https://thecatapi.com/).

Se encarga de consultar el catálogo de razas, normalizarlo y resolver la
búsqueda en tiempo real que consume el buscador del frontend. El catálogo se
guarda en caché unos minutos para no saturar la API externa en cada pulsación
de tecla.
"""

import os
import re
import time
import unicodedata

import httpx

CAT_API_BASE_URL = "https://api.thecatapi.com/v1"
CAT_API_KEY = os.getenv("CAT_API_KEY", "DEMO-API-KEY")
TIMEOUT_SEGUNDOS = 10.0
CACHE_TTL_SEGUNDOS = 600

_cache_razas: dict = {"datos": None, "expira": 0.0}


class ErrorCatAPI(Exception):
    """Error controlado al comunicarse con la API externa de gatos."""

    def __init__(self, mensaje: str, status_code: int = 502):
        super().__init__(mensaje)
        self.status_code = status_code


# Textos por defecto según el idioma cuando la API externa omite algún campo.
_DEFAULTS = {
    "es": {
        "nombre": "Raza sin nombre",
        "origen": "Origen desconocido",
        "temperamento": "Sin temperamento registrado",
        "descripcion": "Sin descripción disponible.",
        "esperanza_vida": "Sin datos",
        "grupo": "Sin clasificar",
    },
    "en": {
        "nombre": "Unnamed breed",
        "origen": "Unknown origin",
        "temperamento": "No temperament recorded",
        "descripcion": "No description available.",
        "esperanza_vida": "No data",
        "grupo": "Unclassified",
    },
}

# Palabras vacías que no aportan a la búsqueda (el usuario suele escribir
# "gato persa" o "razas de Egipto").
_PALABRAS_VACIAS = {
    "gato", "gatos", "gata", "gatas", "raza", "razas", "de", "del", "el",
    "la", "los", "las", "un", "una", "unos", "unas", "en", "con", "y", "o",
    "que", "por", "para", "muy", "mas", "al", "a", "su", "sus", "es", "son",
    "se", "lo", "le", "como", "buscar", "busca", "ver", "sobre",
}

# Alias en español (sin tildes) -> términos que aparecen en The Cat API
# (que devuelve la información en inglés). Permite buscar "siamés", "Egipto"
# o "juguetón" y encontrar las razas correspondientes.
_SINONIMOS = {
    # Razas
    "persa": ["persian"],
    "persia": ["persian", "iran"],
    "siames": ["siamese", "siam"],
    "siam": ["siamese", "siam"],
    "egipcio": ["egypt"],
    "egipcia": ["egypt"],
    "egipto": ["egypt"],
    "ruso": ["russian"],
    "rusa": ["russian"],
    "rusia": ["russian"],
    "britanico": ["british"],
    "britanica": ["british"],
    "bengali": ["bengal"],
    "bengala": ["bengal"],
    "esfinge": ["sphynx"],
    "calvo": ["hairless", "sphynx"],
    "calva": ["hairless", "sphynx"],
    "angora": ["angora"],
    "angora turco": ["turkish", "angora"],
    "azul ruso": ["russian"],
    "ruso azul": ["russian"],
    "maine coon": ["maine coon"],
    # Apariencia
    "pelo corto": ["short-haired", "shorthair", "short hair", "short"],
    "pelo largo": ["long-haired", "longhair", "long hair", "semi-longhair"],
    "pelo mediano": ["medium-hair", "medium hair", "medium"],
    "sin pelo": ["hairless", "sphynx"],
    "poco pelo": ["hairless"],
    "sin cola": ["bobtail", "tailless", "manx"],
    "orejas dobladas": ["fold", "scottish"],
    "cara plana": ["flat", "persian"],
    "hipoalergenico": ["hypoallergenic"],
    "hipoalergenica": ["hypoallergenic"],
    "negro": ["black"],
    "negra": ["black"],
    "blanco": ["white"],
    "blanca": ["white"],
    "naranja": ["orange", "ginger"],
    "gris": ["gray", "grey"],
    "atigrado": ["tabby"],
    "rayado": ["tabby", "striped"],
    "manchado": ["spotted"],
    "esponjoso": ["fluffy", "plush"],
    "peludo": ["long-haired", "longhair", "fluffy", "plush"],
    "peluda": ["long-haired", "longhair", "fluffy", "plush"],
    "grande": ["large"],
    "pequeno": ["small"],
    "pequena": ["small"],
    "mediano": ["medium"],
    "mediana": ["medium"],
    "elegante": ["elegant"],
    "musculoso": ["muscular", "athletic"],
    "atletico": ["athletic"],
    "delgado": ["slender", "slim"],
    "robusto": ["robust", "stocky"],
    "esbelto": ["slender", "elegant"],
    "redondo": ["round"],
    # Orígenes
    "tailandia": ["thailand", "thai"],
    "tailandes": ["thailand", "thai"],
    "tailandesa": ["thailand", "thai"],
    "eeuu": ["united states"],
    "usa": ["united states"],
    "estados unidos": ["united states"],
    "estadounidense": ["united states"],
    "reino unido": ["united kingdom", "british"],
    "inglaterra": ["united kingdom", "british"],
    "ingles": ["united kingdom", "british"],
    "inglesa": ["united kingdom", "british"],
    "escocia": ["scotland"],
    "escoces": ["scotland"],
    "escocesa": ["scotland"],
    "irlanda": ["ireland"],
    "irlandes": ["ireland"],
    "noruega": ["norway"],
    "noruego": ["norway"],
    "suecia": ["sweden"],
    "sueco": ["sweden"],
    "finlandia": ["finland"],
    "finlandes": ["finland"],
    "alemania": ["germany"],
    "aleman": ["germany"],
    "alemana": ["germany"],
    "francia": ["france"],
    "frances": ["france"],
    "francesa": ["france"],
    "japon": ["japan"],
    "japones": ["japan"],
    "japonesa": ["japan"],
    "china": ["china"],
    "chino": ["china"],
    "turquia": ["turkey"],
    "turco": ["turkey"],
    "turca": ["turkey"],
    "grecia": ["greece"],
    "griego": ["greece"],
    "griega": ["greece"],
    "chipre": ["cyprus"],
    "chipriota": ["cyprus"],
    "canada": ["canada"],
    "canadiense": ["canada"],
    "australia": ["australia"],
    "australiano": ["australia"],
    "brasil": ["brazil"],
    "brasileno": ["brazil"],
    "kenia": ["kenya"],
    "keniata": ["kenya"],
    "israel": ["israel"],
    "birmania": ["burma", "myanmar"],
    "myanmar": ["myanmar", "burma"],
    "indonesia": ["indonesia"],
    "indonesio": ["indonesia"],
    "singapur": ["singapore"],
    "ucrania": ["ukraine"],
    "ucraniano": ["ukraine"],
    "emiratos arabes": ["united arab emirates"],
    "europa": ["europe"],
    "europeo": ["europe"],
    "mundo": ["worldwide"],
    "mundial": ["worldwide"],
    "isla de man": ["isle of man"],
    # Temperamento
    "jugueton": ["playful"],
    "juguetona": ["playful"],
    "activo": ["active"],
    "activa": ["active"],
    "carinoso": ["affectionate", "loving"],
    "carinosa": ["affectionate", "loving"],
    "afectuoso": ["affectionate", "loving"],
    "afectuosa": ["affectionate", "loving"],
    "amoroso": ["loving", "affectionate"],
    "amorosa": ["loving", "affectionate"],
    "inteligente": ["intelligent", "clever", "smart"],
    "listo": ["clever", "smart", "intelligent"],
    "lista": ["clever", "smart", "intelligent"],
    "tranquilo": ["calm", "quiet", "relaxed"],
    "tranquila": ["calm", "quiet", "relaxed"],
    "sociable": ["social", "sociable", "outgoing"],
    "social": ["social", "sociable"],
    "curioso": ["curious"],
    "curiosa": ["curious"],
    "independiente": ["independent"],
    "energico": ["energetic", "active"],
    "energica": ["energetic", "active"],
    "energetico": ["energetic", "active"],
    "amigable": ["friendly", "social"],
    "amistoso": ["friendly"],
    "amistosa": ["friendly"],
    "leal": ["loyal", "devoted"],
    "fiel": ["loyal", "devoted"],
    "docil": ["gentle", "docile"],
    "gentil": ["gentle"],
    "manso": ["gentle", "calm"],
    "mansa": ["gentle", "calm"],
    "valiente": ["bold", "fearless"],
    "atrevido": ["bold"],
    "timido": ["shy"],
    "timida": ["shy"],
    "vocal": ["vocal", "talkative"],
    "hablador": ["vocal", "talkative"],
    "agil": ["agile"],
    "vivaz": ["lively"],
    "dulce": ["sweet"],
    "tierno": ["sweet", "gentle"],
    "tierna": ["sweet", "gentle"],
    "paciente": ["patient"],
    "educado": ["polite"],
    "alerta": ["alert"],
    "confiado": ["confident"],
    "seguro": ["confident"],
    "extrovertido": ["outgoing"],
    "extrovertida": ["outgoing"],
    "sensible": ["sensitive"],
    "territorial": ["territorial"],
    "dominante": ["dominant"],
    "exigente": ["demanding"],
    "callado": ["quiet"],
    "callada": ["quiet"],
    "relajado": ["relaxed", "calm"],
    "relajada": ["relaxed", "calm"],
    "cauteloso": ["cautious"],
    "divertido": ["playful", "fun"],
    "divertida": ["playful", "fun"],
    "inquieto": ["active", "energetic"],
    "inquieta": ["active", "energetic"],
    # Entorno / usos
    "familiar": ["family", "families"],
    "familia": ["family", "families"],
    "ninos": ["children", "kids", "family"],
    "nino": ["children", "kids"],
    "perros": ["dogs"],
    "perro": ["dogs"],
    "caza": ["hunting", "hunter"],
    "ratones": ["mice", "hunting"],
    "agua": ["water", "swimming"],
    "nadador": ["swimming", "water"],
}

# Campos sobre los que se busca, de mayor a menor peso en el ranking.
_CAMPOS_BUSQUEDA = (
    ("_nombre", 100),
    ("_alt", 80),
    ("_origen", 60),
    ("_temperamento", 50),
    ("_grupo", 40),
    ("_descripcion", 25),
    ("_esperanza_vida", 15),
)


def normalizar_texto(texto: str) -> str:
    """Pasa a minúsculas, quita tildes y compacta espacios."""
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texto.lower()).strip()


def _variantes_de_palabra(palabra: str) -> list[str]:
    """Devuelve la palabra, su posible singular y sus sinónimos en inglés."""
    candidatas = [palabra]
    if len(palabra) > 3 and palabra.endswith("s"):
        singular = palabra[:-1]
        candidatas.append(singular)
        if singular.endswith("e") and len(singular) > 4:
            # "juguetones" -> "juguetone" -> "jugueton"
            candidatas.append(singular[:-1])

    variantes: list[str] = []
    for candidata in candidatas:
        variantes.append(candidata)
        variantes.extend(_SINONIMOS.get(candidata, []))

    return list(dict.fromkeys(variantes))


def _grupos_de_busqueda(consulta: str) -> list[list[str]]:
    """Convierte la consulta en grupos de variantes que deben coincidir (AND)."""
    texto = normalizar_texto(consulta)
    grupos: list[list[str]] = []

    # Primero se consumen las expresiones de varias palabras ("sin pelo",
    # "estados unidos"...), de la más larga a la más corta.
    frases = sorted((clave for clave in _SINONIMOS if " " in clave), key=len, reverse=True)
    for frase in frases:
        patron = r"(?<![a-z0-9])" + re.escape(frase) + r"(?![a-z0-9])"
        if re.search(patron, texto):
            grupos.append([frase, *_SINONIMOS[frase]])
            texto = re.sub(patron, " ", texto, count=1)

    for palabra in re.findall(r"[a-z0-9]+", texto):
        if palabra in _PALABRAS_VACIAS:
            continue
        grupos.append(_variantes_de_palabra(palabra))

    return grupos


def _coincide(texto: str, variante: str) -> bool:
    """True si la variante inicia una palabra dentro del texto normalizado."""
    if not texto or not variante:
        return False
    patron = r"(?<![a-z0-9])" + re.escape(variante)
    return re.search(patron, texto) is not None


def _puntuar_raza(raza: dict, grupos: list[list[str]]) -> int:
    """Puntúa una raza; devuelve 0 si no cumple algún grupo de la consulta."""
    if not grupos:
        return 1

    total = 0
    for variantes in grupos:
        mejor = 0
        for campo, peso in _CAMPOS_BUSQUEDA:
            texto = raza.get(campo) or ""
            if not texto:
                continue
            for variante in variantes:
                if _coincide(texto, variante):
                    valor = peso
                    if campo == "_nombre" and texto.startswith(variante):
                        valor += 15
                    mejor = max(mejor, valor)
                    break
        if mejor == 0:
            return 0
        total += mejor

    return total


def _normalizar_raza(raza: dict) -> dict:
    peso = raza.get("weight") if isinstance(raza.get("weight"), dict) else {}
    imagen = raza.get("image") if isinstance(raza.get("image"), dict) else {}
    raza_id = str(raza.get("id") or "")

    url_imagen = imagen.get("url")
    if not url_imagen and raza.get("reference_image_id"):
        url_imagen = f"https://cdn2.thecatapi.com/images/{raza['reference_image_id']}.jpg"
    # Algunas razas poco conocidas no tienen foto en The Cat API: se deja en
    # None para que el frontend muestre el marcador de imagen no disponible.

    publico = {
        "id": raza_id,
        "nombre": raza.get("name") or None,
        "origen": raza.get("origin") or None,
        "temperamento": raza.get("temperament") or None,
        "descripcion": raza.get("description") or None,
        "esperanza_vida": raza.get("life_span") or None,
        "grupo": raza.get("breed_group") or None,
        "peso_metrico": peso.get("metric"),
        "imagen_url": url_imagen,
        "wikipedia_url": raza.get("wikipedia_url") or None,
    }

    return {
        **publico,
        "_nombre": normalizar_texto(raza.get("name") or ""),
        "_alt": normalizar_texto(raza.get("alt_names") or ""),
        "_origen": normalizar_texto(raza.get("origin") or ""),
        "_temperamento": normalizar_texto(raza.get("temperament") or ""),
        "_grupo": normalizar_texto(raza.get("breed_group") or ""),
        "_descripcion": normalizar_texto(raza.get("description") or ""),
        "_esperanza_vida": normalizar_texto(raza.get("life_span") or ""),
    }


def _aplicar_defaults(raza: dict, lang: str = "es") -> dict:
    """Rellena campos vacíos con textos por defecto en el idioma solicitado."""
    idioma = "en" if lang == "en" else "es"
    defaults = _DEFAULTS[idioma]
    return {
        **raza,
        "nombre": raza["nombre"] or defaults["nombre"],
        "origen": raza["origen"] or defaults["origen"],
        "temperamento": raza["temperamento"] or defaults["temperamento"],
        "descripcion": raza["descripcion"] or defaults["descripcion"],
        "esperanza_vida": raza["esperanza_vida"] or defaults["esperanza_vida"],
        "grupo": raza["grupo"] or defaults["grupo"],
    }


async def _solicitar_cat_api(ruta: str, params: dict | None = None, lang: str = "es"):
    es_en = lang == "en"
    headers = {"x-api-key": CAT_API_KEY} if CAT_API_KEY else {}

    try:
        async with httpx.AsyncClient(
            base_url=CAT_API_BASE_URL,
            timeout=TIMEOUT_SEGUNDOS,
            headers=headers,
        ) as cliente:
            respuesta = await cliente.get(ruta, params=params)
    except httpx.TimeoutException as exc:
        raise ErrorCatAPI(
            "The Cat API took too long to respond. Please try again."
            if es_en
            else "The Cat API tardó demasiado en responder. Intenta de nuevo.",
            status_code=504,
        ) from exc
    except httpx.HTTPError as exc:
        raise ErrorCatAPI(
            "Could not connect to The Cat API. Check your internet connection."
            if es_en
            else "No se pudo conectar con The Cat API. Revisa tu conexión a internet.",
        ) from exc

    if respuesta.status_code >= 400:
        raise ErrorCatAPI(
            f"The Cat API responded with an error ({respuesta.status_code}). Try again later."
            if es_en
            else f"The Cat API respondió con un error ({respuesta.status_code}). Intenta más tarde.",
        )

    try:
        return respuesta.json()
    except ValueError as exc:
        raise ErrorCatAPI(
            "The Cat API returned an invalid response."
            if es_en
            else "The Cat API devolvió una respuesta inválida."
        ) from exc


async def obtener_catalogo(forzar_recarga: bool = False, lang: str = "es") -> list[dict]:
    """Devuelve las razas normalizadas (con caché de CACHE_TTL_SEGUNDOS)."""
    es_en = lang == "en"
    ahora = time.monotonic()
    datos = _cache_razas["datos"]

    if not forzar_recarga and datos is not None and ahora < _cache_razas["expira"]:
        return datos

    brutos = await _solicitar_cat_api("/breeds", lang=lang)
    if not isinstance(brutos, list):
        raise ErrorCatAPI(
            "The Cat API returned an unexpected format while listing breeds."
            if es_en
            else "The Cat API devolvió un formato inesperado al listar las razas."
        )

    catalogo = [
        _normalizar_raza(raza)
        for raza in brutos
        if isinstance(raza, dict) and raza.get("id")
    ]
    if not catalogo:
        raise ErrorCatAPI(
            "The Cat API did not return any available breeds."
            if es_en
            else "The Cat API no devolvió razas disponibles."
        )

    # La API a veces repite razas con distinto id (p. ej. "Chausie"): nos
    # quedamos con una sola entrada, priorizando la que tiene imagen propia.
    unicas: dict[str, dict] = {}
    for raza in catalogo:
        existente = unicas.get(raza["_nombre"])
        if existente is None or (
            not existente["imagen_url"] and raza["imagen_url"]
        ):
            unicas[raza["_nombre"]] = raza
    catalogo = list(unicas.values())

    _cache_razas["datos"] = catalogo
    _cache_razas["expira"] = ahora + CACHE_TTL_SEGUNDOS
    return catalogo


async def listar_razas(limite: int, lang: str = "es") -> tuple[int, list[dict]]:
    """Catálogo inicial ordenado alfabéticamente."""
    catalogo = await obtener_catalogo(lang=lang)
    ordenadas = sorted(catalogo, key=lambda raza: (raza["_nombre"], raza["id"]))
    return len(ordenadas), [_aplicar_defaults(r, lang) for r in ordenadas[:limite]]


async def buscar_razas(consulta: str, limite: int, lang: str = "es") -> tuple[int, list[dict]]:
    """Busca razas por nombre, origen, temperamento, grupo o descripción.

    Devuelve (total_de_coincidencias, mejores_resultados).
    """
    catalogo = await obtener_catalogo(lang=lang)
    grupos = _grupos_de_busqueda(consulta)

    coincidencias: list[tuple[int, dict]] = []
    for raza in catalogo:
        puntaje = _puntuar_raza(raza, grupos)
        if puntaje > 0:
            coincidencias.append((puntaje, raza))

    coincidencias.sort(key=lambda item: (-item[0], item[1]["_nombre"], item[1]["id"]))
    return len(coincidencias), [_aplicar_defaults(r, lang) for _, r in coincidencias[:limite]]