const diccionarios = {
  es: {
    // HTML estático y títulos
    title_auth: "Cat API · Iniciar sesión",
    title_main: "Cat API · Buscador de razas",
    auth_subtitle: "Inicia sesión o crea tu cuenta para explorar razas de gatos con datos de The Cat API.",
    tab_login: "Iniciar sesión",
    tab_register: "Crear cuenta",
    lbl_email: "Correo electrónico",
    ph_email: "tu@correo.com",
    lbl_password: "Contraseña",
    ph_login_pass: "Tu contraseña",
    btn_login: "Iniciar sesión",
    lbl_name: "Nombre",
    ph_name: "Ana",
    lbl_lastname: "Apellido",
    ph_lastname: "Pérez",
    ph_pass_example: "Ej: Prueba1!",
    lbl_confirm: "Confirmar contraseña",
    ph_confirm: "Repite la contraseña",
    btn_register: "Crear cuenta",
    rule_len: "Mínimo 8 caracteres",
    rule_upper: "Al menos una mayúscula",
    rule_lower: "Al menos una minúscula",
    rule_num: "Al menos un número",
    rule_special: "Al menos un signo especial",
    rule_spaces: "Sin espacios",

    // Barra superior
    nav_home: "Inicio",
    nav_search: "Buscador",
    nav_breeds: "Razas",
    btn_logout: "Cerrar sesión",
    brand_subtitle: "The Cat API · Sección del Martes",


    // Sección Hero
    hero_badge: "🐾 Explorador de razas · The Cat API",
    hero_title: "Todas las razas.",
    hero_title_em: "Un solo",
    hero_title_end: " buscador.",
    hero_desc: "Explora más de 100 razas de gatos de todo el mundo con datos reales de The Cat API. Nuestro backend en FastAPI reúne origen, temperamento, esperanza de vida y características para que encuentres a tu gato ideal en tiempo real.",
    hero_btn_explore: "🔍 Explorar razas",
    hero_btn_catalog: "Ver catálogo",
    hero_caption: "Van turco · Turquía",
    hero_meow_1: "🐾 ¡Miau!",
    hero_meow_2: "😺 Miau miau~",
    hero_scroll: "Desliza y descubre las razas",

    // Buscador y resultados
    search_badge: "Buscador en tiempo real",
    search_title: "Encuentra tu raza ideal",
    search_desc: "Escribe un nombre, un país de origen o un temperamento: los resultados se actualizan mientras escribes.",
    search_ph: "Busca una raza, país o temperamento…",
    try_with: "Prueba con:",
    chip_siamese: "Siamés",
    chip_persian: "Persa",
    chip_egypt: "Egipto",
    chip_playful: "Juguetón",
    chip_hairless: "Sin pelo",
    res_badge: "Catálogo de razas",
    res_title: "Gatos de todo el mundo",
    res_note: "Datos en vivo de The Cat API · Backend FastAPI",
    err_load_title: "No se pudieron cargar los datos",
    btn_retry: "Reintentar",
    footer_note: "Datos proporcionados por The Cat API (thecatapi.com)",

    // JS dinámico (app.js)
    btn_login_loading: "Ingresando…",
    btn_register_loading: "Creando cuenta…",
    pass_match: "✓ Las contraseñas coinciden",
    pass_no_match: "✗ Las contraseñas no coinciden",
    err_pass_rules: "La contraseña no cumple todas las reglas de seguridad.",
    err_login: "No se pudo iniciar sesión.",
    err_register: "No se pudo completar el registro.",
    err_session_expired: "Tu sesión expiró. Inicia sesión nuevamente.",
    err_server: "No se pudo conectar con el servidor ({url}). Verifica que FastAPI esté corriendo.",
    err_unexpected: "Ocurrió un error inesperado.",
    err_load: "No se pudieron obtener los datos.",
    loading_search: "Buscando coincidencias para “{q}”…",
    loading_catalog: "Cargando razas destacadas…",
    empty_title: "Sin resultados",
    empty_text: "No encontramos razas para “{q}”.",
    empty_help: "Prueba con un nombre (Siamés, Persa), un país (Egipto, Rusia) o un temperamento (juguetón, tranquilo).",
    empty_data_title: "Sin datos",
    empty_data_text: "The Cat API no devolvió razas en este momento.",
    empty_data_help: "Intenta recargar la página en unos segundos.",
    short_query_summary: "Escribe al menos 2 letras para buscar.",
    short_query_title: "Sigue escribiendo…",
    short_query_help: "Puedes buscar por nombre, país de origen o temperamento.",
    summary_search: "Mostrando {n} de {total} {label} para “{q}” · Fuente: {source}",
    summary_catalog: "Razas destacadas: {n} de {total} · Escribe arriba para buscar entre todas en tiempo real.",
    match_one: "coincidencia",
    match_other: "coincidencias",
    no_data: "Sin datos",
    years: "{v} años",
    no_img: "No hay imagen descriptiva disponible",
    no_desc: "Sin descripción disponible.",
    lbl_lifespan: "Esperanza de vida",
    lbl_weight: "Peso",
    lbl_group: "Grupo",
    more_wiki: "Más información en Wikipedia ↗"
  },
  en: {
    // HTML estático y títulos
    title_auth: "Cat API · Sign in",
    title_main: "Cat API · Breed finder",
    auth_subtitle: "Sign in or create your account to explore cat breeds with data from The Cat API.",
    tab_login: "Sign in",
    tab_register: "Create account",
    lbl_email: "Email address",
    ph_email: "you@email.com",
    lbl_password: "Password",
    ph_login_pass: "Your password",
    btn_login: "Sign in",
    lbl_name: "First name",
    ph_name: "Anna",
    lbl_lastname: "Last name",
    ph_lastname: "Smith",
    ph_pass_example: "Ex: Test1!",
    lbl_confirm: "Confirm password",
    ph_confirm: "Repeat password",
    btn_register: "Create account",
    rule_len: "At least 8 characters",
    rule_upper: "At least one uppercase letter",
    rule_lower: "At least one lowercase letter",
    rule_num: "At least one number",
    rule_special: "At least one special character",
    rule_spaces: "No spaces",

    // Barra superior
    nav_home: "Home",
    nav_search: "Search",
    nav_breeds: "Breeds",
    btn_logout: "Log out",
    brand_subtitle: "The Cat API · Tuesday Section",



    // Sección Hero
    hero_badge: "🐾 Breed Explorer · The Cat API",
    hero_title: "Every breed.",
    hero_title_em: "One single",
    hero_title_end: " search.",
    hero_desc: "Explore over 100 cat breeds from around the world with real data from The Cat API. Our FastAPI backend brings together origin, temperament, lifespan, and traits so you can find your ideal cat in real time.",
    hero_btn_explore: "🔍 Explore breeds",
    hero_btn_catalog: "View catalog",
    hero_caption: "Turkish Van · Turkey",
    hero_meow_1: "🐾 Meow!",
    hero_meow_2: "😺 Meow meow~",
    hero_scroll: "Scroll to discover breeds",

    // Buscador y resultados
    search_badge: "Real-time search",
    search_title: "Find your ideal breed",
    search_desc: "Type a name, country of origin, or temperament: results update as you type.",
    search_ph: "Search a breed, country, or temperament…",
    try_with: "Try:",
    chip_siamese: "Siamese",
    chip_persian: "Persian",
    chip_egypt: "Egypt",
    chip_playful: "Playful",
    chip_hairless: "Hairless",
    res_badge: "Breed catalog",
    res_title: "Cats from around the world",
    res_note: "Live data from The Cat API · FastAPI Backend",
    err_load_title: "Could not load data",
    btn_retry: "Retry",
    footer_note: "Data provided by The Cat API (thecatapi.com)",

    // JS dinámico (app.js)
    btn_login_loading: "Signing in…",
    btn_register_loading: "Creating account…",
    pass_match: "✓ Passwords match",
    pass_no_match: "✗ Passwords do not match",
    err_pass_rules: "Password does not meet all security rules.",
    err_login: "Could not sign in.",
    err_register: "Could not complete registration.",
    err_session_expired: "Your session expired. Please sign in again.",
    err_server: "Could not connect to server ({url}). Verify FastAPI is running.",
    err_unexpected: "An unexpected error occurred.",
    err_load: "Could not load data.",
    loading_search: "Searching matches for “{q}”…",
    loading_catalog: "Loading featured breeds…",
    empty_title: "No results",
    empty_text: "We couldn't find breeds for “{q}”.",
    empty_help: "Try a name (Siamese, Persian), a country (Egypt, Russia), or a temperament (playful, calm).",
    empty_data_title: "No data",
    empty_data_text: "The Cat API did not return breeds at this moment.",
    empty_data_help: "Try reloading the page in a few seconds.",
    short_query_summary: "Type at least 2 letters to search.",
    short_query_title: "Keep typing…",
    short_query_help: "You can search by name, country of origin, or temperament.",
    summary_search: "Showing {n} of {total} {label} for “{q}” · Source: {source}",
    summary_catalog: "Featured breeds: {n} of {total} · Type above to search in real time.",
    match_one: "match",
    match_other: "matches",
    no_data: "No data",
    years: "{v} years",
    no_img: "No descriptive image available",
    no_desc: "No description available.",
    lbl_lifespan: "Lifespan",
    lbl_weight: "Weight",
    lbl_group: "Group",
    more_wiki: "More info on Wikipedia ↗"
  }
};

let idiomaActual = localStorage.getItem("lang") || "es";

window.t = function (clave, vars = {}) {
  const texto = (diccionarios[idiomaActual] && diccionarios[idiomaActual][clave]) || clave;
  return texto.replace(/\{(\w+)\}/g, (_, k) => (vars[k] !== undefined ? vars[k] : `{${k}}`));
};

function aplicarIdioma(lang) {
  idiomaActual = lang;
  localStorage.setItem("lang", lang);
  document.documentElement.lang = lang;

  const textos = diccionarios[lang];

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const clave = el.getAttribute("data-i18n");
    if (textos[clave]) el.textContent = textos[clave];
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const clave = el.getAttribute("data-i18n-placeholder");
    if (textos[clave]) el.placeholder = textos[clave];
  });

  document.querySelectorAll("[data-toggle-lang]").forEach((btn) => {
    btn.textContent = lang === "es" ? "EN 🇺🇸" : "ES 🇪🇸";
  });

  window.dispatchEvent(new CustomEvent("idiomaCambiado", { detail: lang }));
}

document.querySelectorAll("[data-toggle-lang]").forEach((btn) => {
  btn.addEventListener("click", () => {
    aplicarIdioma(idiomaActual === "es" ? "en" : "es");
  });
});

aplicarIdioma(idiomaActual);