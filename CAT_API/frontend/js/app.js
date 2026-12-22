// =====================================================================
    // Configuración
    // =====================================================================
    const PARAMETROS_URL = new URLSearchParams(window.location.search);
    // Si el frontend se sirve desde FastAPI (puerto 8000) usa el mismo origen;
    // si se abre como archivo o con otro servidor apunta al backend local.
    const API_URL =
      PARAMETROS_URL.get("api") ||
      (window.location.port === "8000" ? window.location.origin : "http://127.0.0.1:8000");

    const CLAVE_TOKEN = "access_token";
    const LIMITE_RESULTADOS = 12;
    const RETARDO_BUSQUEDA_MS = 250;
    const INTERVALO_SLIDE_MS = 6000;

    // Imágenes reales de razas (The Cat API) para el slideshow decorativo del login.
    const SLIDES_LOGIN = [
      {
        url: "https://cdn2.thecatapi.com/images/Pqtwt4FCq.jpg",
        nombre: { es: "Persa", en: "Persian" },
        origen: { es: "Irán (Persia)", en: "Iran (Persia)" },
      },
      {
        url: "https://cdn2.thecatapi.com/images/1TcC-kiI1.jpg",
        nombre: { es: "Korat", en: "Korat" },
        origen: { es: "Tailandia", en: "Thailand" },
      },
      {
        url: "https://cdn2.thecatapi.com/images/KrDYENsA3.jpg",
        nombre: { es: "Dragon Li", en: "Dragon Li" },
        origen: { es: "China", en: "China" },
      },
      {
        url: "https://cdn2.thecatapi.com/images/NHiuHD4Ax.jpg",
        nombre: { es: "Van turco", en: "Turkish Van" },
        origen: { es: "Turquía", en: "Turkey" },
      },
      {
        url: "https://cdn2.thecatapi.com/images/yLnM69IIz.jpg",
        nombre: { es: "Somalí", en: "Somali" },
        origen: { es: "Estados Unidos", en: "United States" },
      },
      {
        url: "https://cdn2.thecatapi.com/images/NZpO4pU56M.jpg",
        nombre: { es: "Bobtail de las Kuriles", en: "Kurilian Bobtail" },
        origen: { es: "Rusia", en: "Russia" },
      },
    ];

    const $ = (id) => document.getElementById(id);

    // Elementos de autenticación
    const vistaAuth = $("vista-auth");
    const vistaPrincipal = $("vista-principal");
    const tabLogin = $("tab-login");
    const tabRegistro = $("tab-registro");
    const formLogin = $("form-login");
    const formRegistro = $("form-registro");
    const loginEmail = $("login-email");
    const loginPassword = $("login-password");
    const btnLogin = $("btn-login");
    const regNombre = $("reg-nombre");
    const regApellido = $("reg-apellido");
    const regEmail = $("reg-email");
    const regPassword = $("reg-password");
    const regConfirmar = $("reg-confirmar");
    const btnRegistro = $("btn-registro");
    const coincidenciaMsg = $("coincidencia-msg");
    const alertaAuth = $("alerta-auth");
    const alertaImg = $("alerta-auth-img");
    const alertaTexto = $("alerta-auth-texto");

    // Elementos del slideshow decorativo del login
    const slideA = $("slide-a");
    const slideB = $("slide-b");
    const slideNombre = $("slide-nombre");
    const slideOrigen = $("slide-origen");
    const slidePuntos = $("slide-puntos");
    const slideshow = {
      indice: 0,
      capaActiva: null,
      temporizador: null,
    };

    const reglasEl = {
      longitud: $("r-longitud"),
      mayuscula: $("r-mayuscula"),
      minuscula: $("r-minuscula"),
      numero: $("r-numero"),
      especial: $("r-especial"),
      sinEspacios: $("r-sin-espacios"),
    };

    // Elementos de la vista principal
    const usuarioInicial = $("usuario-inicial");
    const usuarioNombre = $("usuario-nombre");
    const usuarioEmail = $("usuario-email");
    const btnLogout = $("btn-logout");
    const formBusqueda = $("form-busqueda");
    const inputBusqueda = $("input-busqueda");
    const btnLimpiar = $("btn-limpiar");
    const spinnerBusqueda = $("spinner-busqueda");
    const resumenResultados = $("resumen-resultados");
    const gridRazas = $("grid-razas");
    const estadoVacio = $("estado-vacio");
    const estadoVacioTitulo = $("estado-vacio-titulo");
    const estadoVacioTexto = $("estado-vacio-texto");
    const estadoVacioAyuda = $("estado-vacio-ayuda");
    const estadoError = $("estado-error");
    const estadoErrorTexto = $("estado-error-texto");
    const btnReintentar = $("btn-reintentar");

    // Imagen del hero: si falla la principal, se usa otra foto de The Cat API.
    const heroFoto = $("hero-foto");
    if (heroFoto) {
      heroFoto.addEventListener("error", () => {
        if (!heroFoto.dataset.reintento) {
          heroFoto.dataset.reintento = "1";
          heroFoto.src = SLIDES_LOGIN[2].url;
        }
      });
    }

    // Estado de la aplicación
    const estado = {
      token: leerToken(),
      usuario: null,
      controlador: null,     // AbortController de la petición en curso
      temporizador: null,    // temporizador del debounce del buscador
      reintentar: null,      // acción del botón "Reintentar"
    };

    // =====================================================================
    // Utilidades generales
    // =====================================================================
    function leerToken() {
      try { return localStorage.getItem(CLAVE_TOKEN); } catch (_) { return null; }
    }
    function guardarToken(token) {
      try { localStorage.setItem(CLAVE_TOKEN, token); } catch (_) { /* sin almacenamiento */ }
    }
    function borrarToken() {
      try { localStorage.removeItem(CLAVE_TOKEN); } catch (_) { /* sin almacenamiento */ }
    }

    function bloquearBoton(boton, bloqueado, texto) {
      boton.disabled = bloqueado;
      boton.textContent = texto;
    }

    /**
     * Realiza una petición al backend y normaliza los errores:
     * lanza { status, mensaje, catImageUrl } o el AbortError original.
     */
    async function peticion(ruta, { method = "GET", body = null, auth = true, signal } = {}) {
      const headers = {
        "Accept-Language": localStorage.getItem("lang") || "es",
      };
      if (body !== null) headers["Content-Type"] = "application/json";
      if (auth && estado.token) headers["Authorization"] = `Bearer ${estado.token}`;

      let respuesta;
      try {
        respuesta = await fetch(`${API_URL}${ruta}`, {
          method,
          headers,
          body: body !== null ? JSON.stringify(body) : undefined,
          signal,
        });
      } catch (error) {
        if (error && error.name === "AbortError") throw error;
        throw {
          status: 0,
          mensaje: t("err_server", { url: API_URL }),
          catImageUrl: null,
        };
      }

      let datos = {};
      try { datos = await respuesta.json(); } catch (_) { datos = {}; }

      if (!respuesta.ok) {
        throw {
          status: respuesta.status,
          mensaje: datos.mensaje || datos.detail || `HTTP ${respuesta.status}`,
          catImageUrl: datos.cat_image_url || null,
        };
      }

      return datos;
    }

    // =====================================================================
    // Slideshow decorativo de la pantalla de inicio de sesión
    // =====================================================================
    function actualizarTextoSlide(slide) {
      const lang = localStorage.getItem("lang") || "es";
      slideNombre.style.opacity = "0";
      slideOrigen.style.opacity = "0";
      window.setTimeout(() => {
        slideNombre.textContent = slide.nombre[lang] || slide.nombre.es;
        slideOrigen.textContent = slide.origen[lang] || slide.origen.es;
        slideNombre.style.opacity = "1";
        slideOrigen.style.opacity = "1";
      }, 250);
    }

    function marcarPuntosSlide(indice) {
      const puntos = slidePuntos.children;
      for (let i = 0; i < puntos.length; i += 1) {
        puntos[i].classList.toggle("activo", i === indice);
      }
    }

    function precargarImagen(url) {
      if (!url) return;
      const imagen = new Image();
      imagen.src = url;
    }

    function mostrarSlideLogin(indice) {
      const total = SLIDES_LOGIN.length;
      if (total === 0 || !slideA || !slideB) return;

      const nuevoIndice = ((indice % total) + total) % total;
      const slide = SLIDES_LOGIN[nuevoIndice];
      slideshow.indice = nuevoIndice;

      const capaOculta = slideshow.capaActiva === slideA ? slideB : slideA;

      let activado = false;
      const activar = () => {
        if (activado) return;
        activado = true;
        capaOculta.onload = null;
        capaOculta.onerror = null;
        capaOculta.classList.add("activa");
        if (slideshow.capaActiva) slideshow.capaActiva.classList.remove("activa");
        slideshow.capaActiva = capaOculta;
        actualizarTextoSlide(slide);
        marcarPuntosSlide(nuevoIndice);
        if (total > 1) precargarImagen(SLIDES_LOGIN[(nuevoIndice + 1) % total].url);
      };

      capaOculta.style.background = "";
      capaOculta.onload = activar;
      capaOculta.onerror = () => {
        // Si la imagen falla se muestra el degradado de fondo y se conserva el texto.
        capaOculta.removeAttribute("src");
        capaOculta.style.background = "linear-gradient(140deg, #1f2937, #4b5563)";
        activar();
      };
      capaOculta.src = slide.url;
      if (capaOculta.complete && capaOculta.naturalWidth > 0) activar();
    }

    function iniciarSlideshowLogin() {
      if (!slideA || !slideB || SLIDES_LOGIN.length === 0) return;

      SLIDES_LOGIN.forEach((_, i) => {
        const punto = document.createElement("span");
        if (i === 0) punto.classList.add("activo");
        slidePuntos.appendChild(punto);
      });

      const primera = SLIDES_LOGIN[0];
      slideshow.indice = 0;
      slideshow.capaActiva = slideA;
      slideA.onload = () => { slideA.onload = null; };
      slideA.onerror = () => {
        slideA.onerror = null;
        slideA.removeAttribute("src");
      };
      slideA.src = primera.url;
      slideA.classList.add("activa");
      actualizarTextoSlide(primera);
      marcarPuntosSlide(0);

      const movimientoReducido =
        typeof window.matchMedia === "function" &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      if (SLIDES_LOGIN.length < 2 || movimientoReducido) return;

      precargarImagen(SLIDES_LOGIN[1].url);
      slideshow.temporizador = window.setInterval(() => {
        // No avanzamos si la pestaña está oculta o el usuario ya inició sesión.
        if (document.hidden || vistaAuth.hidden) return;
        mostrarSlideLogin(slideshow.indice + 1);
      }, INTERVALO_SLIDE_MS);
    }

    // =====================================================================
    // Alertas y pestañas de autenticación
    // =====================================================================
    function mostrarAlerta(tipo, mensaje, catUrl = null) {
      alertaAuth.hidden = false;
      alertaAuth.className = `alerta ${tipo}`;
      alertaTexto.textContent = mensaje;
      if (catUrl) {
        alertaImg.src = catUrl;
        alertaImg.hidden = false;
      } else {
        alertaImg.hidden = true;
        alertaImg.removeAttribute("src");
      }
    }

    function ocultarAlerta() {
      alertaAuth.hidden = true;
      alertaImg.hidden = true;
      alertaImg.removeAttribute("src");
      alertaTexto.textContent = "";
    }

    alertaImg.addEventListener("error", () => { alertaImg.hidden = true; });

    function activarPestana(nombre, { limpiarAlerta = true, enfocar = true } = {}) {
      const esLogin = nombre === "login";
      formLogin.hidden = !esLogin;
      formRegistro.hidden = esLogin;
      tabLogin.classList.toggle("activo", esLogin);
      tabRegistro.classList.toggle("activo", !esLogin);
      tabLogin.setAttribute("aria-selected", String(esLogin));
      tabRegistro.setAttribute("aria-selected", String(!esLogin));
      if (limpiarAlerta) ocultarAlerta();
      if (enfocar) (esLogin ? loginEmail : regNombre).focus();
    }

    tabLogin.addEventListener("click", () => activarPestana("login"));
    tabRegistro.addEventListener("click", () => activarPestana("registro"));

    // =====================================================================
    // Validaciones en vivo del formulario de registro
    // =====================================================================
    function evaluarReglasPassword(valor) {
      return {
        longitud: valor.length >= 8,
        mayuscula: /\p{Lu}/u.test(valor),
        minuscula: /\p{Ll}/u.test(valor),
        numero: /\d/.test(valor),
        especial: /[^\p{L}\p{N}\s]/u.test(valor),
        sinEspacios: valor.length > 0 && !/\s/.test(valor),
      };
    }

    function passwordEsValida(valor) {
      return Object.values(evaluarReglasPassword(valor)).every(Boolean);
    }

    function actualizarReglasPassword() {
      const cumple = evaluarReglasPassword(regPassword.value);
      for (const [clave, ok] of Object.entries(cumple)) {
        reglasEl[clave].classList.toggle("ok", ok);
      }
    }

    function actualizarCoincidencia() {
      const p1 = regPassword.value;
      const p2 = regConfirmar.value;

      if (!p2) {
        coincidenciaMsg.hidden = true;
        coincidenciaMsg.textContent = "";
        return;
      }

      const coinciden = p1 === p2;
      coincidenciaMsg.hidden = false;
      coincidenciaMsg.textContent = coinciden
        ? t("pass_match")
        : t("pass_no_match");
      coincidenciaMsg.className = `coincidencia ${coinciden ? "ok" : "error"}`;
    }

    regPassword.addEventListener("input", () => {
      actualizarReglasPassword();
      actualizarCoincidencia();
    });
    regConfirmar.addEventListener("input", actualizarCoincidencia);

    // =====================================================================
    // Inicio de sesión, registro y sesión
    // =====================================================================
    function guardarSesion(token, usuario) {
      estado.token = token;
      estado.usuario = usuario;
      guardarToken(token);
    }

    function mostrarVistaAuth() {
      vistaPrincipal.hidden = true;
      vistaAuth.hidden = false;
      document.title = t("title_auth");
    }

    function cerrarSesion() {
      abortarPeticion();
      estado.token = null;
      estado.usuario = null;
      estado.reintentar = null;
      borrarToken();

      formLogin.reset();
      formRegistro.reset();
      actualizarReglasPassword();
      actualizarCoincidencia();
      inputBusqueda.value = "";
      actualizarBotonLimpiar();
      gridRazas.replaceChildren();
      estadoVacio.hidden = true;
      estadoError.hidden = true;
      resumenResultados.textContent = "";

      mostrarVistaAuth();
      activarPestana("login", { limpiarAlerta: false, enfocar: false });
    }

    function manejarSesionExpirada(error) {
      cerrarSesion();
      mostrarAlerta(
        "info",
        error.mensaje || t("err_session_expired"),
        error.catImageUrl
      );
    }

    formLogin.addEventListener("submit", async (evento) => {
      evento.preventDefault();
      ocultarAlerta();
      if (!formLogin.reportValidity()) return;

      const email = loginEmail.value.trim();
      const password = loginPassword.value;

      bloquearBoton(btnLogin, true, t("btn_login_loading"));
      try {
        const datos = await peticion("/login", {
          method: "POST",
          body: { email, password },
          auth: false,
        });
        guardarSesion(datos.access_token, datos.usuario);
        loginPassword.value = "";
        entrarAVistaPrincipal();
      } catch (error) {
        mostrarAlerta("error", error.mensaje || t("err_login"), error.catImageUrl);
      } finally {
        bloquearBoton(btnLogin, false, t("btn_login"));
      }
    });

    formRegistro.addEventListener("submit", async (evento) => {
      evento.preventDefault();
      ocultarAlerta();
      if (!formRegistro.reportValidity()) return;

      const payload = {
        nombre: regNombre.value.trim(),
        apellido: regApellido.value.trim(),
        email: regEmail.value.trim(),
        password: regPassword.value,
        confirmar_password: regConfirmar.value,
      };

      if (!passwordEsValida(payload.password)) {
        mostrarAlerta("error", t("err_pass_rules"));
        regPassword.focus();
        return;
      }
      if (payload.password !== payload.confirmar_password) {
        mostrarAlerta("error", t("pass_no_match"));
        regConfirmar.focus();
        return;
      }

      bloquearBoton(btnRegistro, true, t("btn_register_loading"));
      try {
        const datos = await peticion("/register", {
          method: "POST",
          body: payload,
          auth: false,
        });

        formRegistro.reset();
        actualizarReglasPassword();
        actualizarCoincidencia();
        loginEmail.value = payload.email;
        loginPassword.value = "";
        activarPestana("login", { limpiarAlerta: false, enfocar: false });
        mostrarAlerta(
          "exito",
          `${datos.mensaje}`,
          datos.cat_image_url
        );
        loginPassword.focus();
      } catch (error) {
        mostrarAlerta("error", error.mensaje || t("err_register"), error.catImageUrl);
      } finally {
        bloquearBoton(btnRegistro, false, t("btn_register"));
      }
    });

    btnLogout.addEventListener("click", () => {
      cerrarSesion();
      ocultarAlerta();
      loginEmail.focus();
    });

    // =====================================================================
    // Buscador en tiempo real (vista principal)
    // =====================================================================
    function entrarAVistaPrincipal() {
      vistaAuth.hidden = true;
      vistaPrincipal.hidden = false;
      document.title = t("title_main");

      const usuario = estado.usuario || {};
      const nombreCompleto = `${usuario.nombre || ""} ${usuario.apellido || ""}`.trim();
      usuarioNombre.textContent = nombreCompleto || usuario.email || "Usuario";
      usuarioEmail.textContent = usuario.email || "";
      usuarioInicial.textContent = (usuario.nombre || usuario.email || "U").charAt(0).toUpperCase();

      inputBusqueda.value = "";
      actualizarBotonLimpiar();
      cargarCatalogo();
    }

    function actualizarBotonLimpiar() {
      btnLimpiar.hidden = inputBusqueda.value.length === 0;
    }

    function ocultarSpinner() {
      spinnerBusqueda.hidden = true;
      gridRazas.classList.remove("cargando");
    }

    function abortarPeticion() {
      if (estado.controlador) {
        estado.controlador.abort();
        estado.controlador = null;
      }
      clearTimeout(estado.temporizador);
      estado.temporizador = null;
      ocultarSpinner();
    }

    function mostrarCargando(consulta) {
      spinnerBusqueda.hidden = false;
      gridRazas.classList.add("cargando");
      estadoVacio.hidden = true;
      estadoError.hidden = true;
      resumenResultados.textContent = consulta
        ? t("loading_search", { q: consulta })
        : t("loading_catalog");
    }

    function mostrarEstadoVacio({ titulo, texto, ayuda = "" }) {
      estadoError.hidden = true;
      estadoVacio.hidden = false;
      estadoVacioTitulo.textContent = titulo;
      estadoVacioTexto.textContent = texto;
      estadoVacioAyuda.textContent = ayuda;
      estadoVacioAyuda.hidden = !ayuda;
    }

    function mostrarErrorCarga(mensaje, accionReintentar) {
      ocultarSpinner();
      gridRazas.replaceChildren();
      estadoVacio.hidden = true;
      estadoError.hidden = false;
      estadoErrorTexto.textContent = mensaje || t("err_unexpected");
      resumenResultados.textContent = t("err_load");
      estado.reintentar = accionReintentar;
    }

    btnReintentar.addEventListener("click", () => {
      if (typeof estado.reintentar === "function") estado.reintentar();
    });

    function formatearVida(valor) {
      const texto = String(valor || "").trim();
      if (!texto || /^sin/i.test(texto)) return t("no_data");
      return t("years", { v: texto });
    }

    function esUrlSegura(url) {
      return typeof url === "string" && /^https?:\/\//i.test(url);
    }

    function agregarDato(lista, etiqueta, valor) {
      if (!valor) return;
      const contenedor = document.createElement("div");
      const termino = document.createElement("dt");
      termino.textContent = etiqueta;
      const definicion = document.createElement("dd");
      definicion.textContent = valor;
      contenedor.append(termino, definicion);
      lista.appendChild(contenedor);
    }

    function crearMarcadorImagen(raza) {
      const marcador = document.createElement("div");
      marcador.className = "raza-imagen raza-imagen-ausente";
      marcador.setAttribute("role", "img");
      marcador.setAttribute("aria-label", `${t("no_img")} (${raza.nombre})`);

      const icono = document.createElement("span");
      icono.className = "raza-imagen-icono";
      icono.setAttribute("aria-hidden", "true");
      icono.textContent = "🐾";

      const texto = document.createElement("span");
      texto.textContent = t("no_img");

      marcador.append(icono, texto);
      return marcador;
    }

    function crearTarjetaRaza(raza) {
      const tarjeta = document.createElement("article");
      tarjeta.className = "tarjeta-raza";

      // Imagen de la raza o marcador si no hay imagen disponible.
      const contenedorImagen = document.createElement("div");
      contenedorImagen.className = "raza-imagen-contenedor";

      if (raza.imagen_url) {
        const imagen = document.createElement("img");
        imagen.className = "raza-imagen";
        imagen.loading = "lazy";
        imagen.decoding = "async";
        imagen.alt = raza.nombre;
        imagen.addEventListener("error", () => {
          imagen.replaceWith(crearMarcadorImagen(raza));
        });
        imagen.src = raza.imagen_url;
        contenedorImagen.appendChild(imagen);
      } else {
        contenedorImagen.appendChild(crearMarcadorImagen(raza));
      }

      if (raza.origen) {
        const origen = document.createElement("span");
        origen.className = "raza-origen";
        origen.textContent = `📍 ${raza.origen}`;
        contenedorImagen.appendChild(origen);
      }

      const cuerpo = document.createElement("div");
      cuerpo.className = "raza-cuerpo";

      const titulo = document.createElement("h3");
      titulo.className = "raza-nombre";
      titulo.textContent = raza.nombre;
      cuerpo.appendChild(titulo);

      const temperamentos = String(raza.temperamento || "")
        .split(",")
        .map((parte) => parte.trim())
        .filter(Boolean);

      if (temperamentos.length > 0) {
        const lista = document.createElement("ul");
        lista.className = "raza-temperamentos";
        lista.setAttribute("aria-label", "Temperamento");
        for (const temperamento of temperamentos.slice(0, 5)) {
          const item = document.createElement("li");
          item.textContent = temperamento;
          lista.appendChild(item);
        }
        if (temperamentos.length > 5) {
          const extra = document.createElement("li");
          extra.className = "raza-temperamento-extra";
          extra.textContent = `+${temperamentos.length - 5}`;
          extra.title = temperamentos.slice(5).join(", ");
          lista.appendChild(extra);
        }
        cuerpo.appendChild(lista);
      }

      const descripcion = document.createElement("p");
      descripcion.className = "raza-descripcion";
      descripcion.textContent = raza.descripcion || t("no_desc");
      cuerpo.appendChild(descripcion);

      const datos = document.createElement("dl");
      datos.className = "raza-datos";
      agregarDato(datos, t("lbl_lifespan"), formatearVida(raza.esperanza_vida));
      if (raza.peso_metrico) agregarDato(datos, t("lbl_weight"), `${raza.peso_metrico} kg`);
      agregarDato(datos, t("lbl_group"), raza.grupo);
      cuerpo.appendChild(datos);

      if (esUrlSegura(raza.wikipedia_url)) {
        const enlace = document.createElement("a");
        enlace.className = "raza-enlace";
        enlace.href = raza.wikipedia_url;
        enlace.target = "_blank";
        enlace.rel = "noopener noreferrer";
        enlace.textContent = t("more_wiki");
        cuerpo.appendChild(enlace);
      }

      tarjeta.append(contenedorImagen, cuerpo);
      return tarjeta;
    }

    function renderizarResultados(datos, consulta) {
      ocultarSpinner();
      estadoError.hidden = true;

      const resultados = Array.isArray(datos.resultados) ? datos.resultados : [];

      if (resultados.length === 0) {
        gridRazas.replaceChildren();
        if (consulta) {
          resumenResultados.textContent = `0 ${t("match_other")} “${consulta}”`;
          mostrarEstadoVacio({
            titulo: t("empty_title"),
            texto: t("empty_text", { q: consulta }),
            ayuda: t("empty_help"),
          });
        } else {
          resumenResultados.textContent = t("empty_data_text");
          mostrarEstadoVacio({
            titulo: t("empty_data_title"),
            texto: t("empty_data_text"),
            ayuda: t("empty_data_help"),
          });
        }
        return;
      }

      estadoVacio.hidden = true;

      const fragmento = document.createDocumentFragment();
      for (const raza of resultados) fragmento.appendChild(crearTarjetaRaza(raza));
      gridRazas.replaceChildren(fragmento);

      if (consulta) {
        const label = datos.total === 1 ? t("match_one") : t("match_other");
        resumenResultados.textContent = t("summary_search", {
          n: resultados.length,
          total: datos.total,
          label,
          q: consulta,
          source: datos.fuente || "The Cat API",
        });
      } else {
        resumenResultados.textContent = t("summary_catalog", {
          n: resultados.length,
          total: datos.total,
        });
      }
    }

    function mostrarSugerenciaCorta() {
      abortarPeticion();
      gridRazas.replaceChildren();
      resumenResultados.textContent = t("short_query_summary");
      mostrarEstadoVacio({
        titulo: t("short_query_title"),
        texto: t("short_query_summary"),
        ayuda: t("short_query_help"),
      });
    }

    async function cargarCatalogo() {
      abortarPeticion();
      const controlador = new AbortController();
      estado.controlador = controlador;
      mostrarCargando("");

      try {
        const datos = await peticion(`/cats/breeds?limite=${LIMITE_RESULTADOS}`, {
          signal: controlador.signal,
        });
        if (controlador.signal.aborted || inputBusqueda.value.trim() !== "") return;
        renderizarResultados(datos, "");
      } catch (error) {
        if (error && error.name === "AbortError") return;
        if (controlador.signal.aborted || inputBusqueda.value.trim() !== "") return;
        if (error.status === 401) {
          manejarSesionExpirada(error);
          return;
        }
        mostrarErrorCarga(error.mensaje, cargarCatalogo);
      } finally {
        if (estado.controlador === controlador) {
          estado.controlador = null;
          ocultarSpinner();
        }
      }
    }

    async function ejecutarBusqueda(consulta) {
      abortarPeticion();
      const controlador = new AbortController();
      estado.controlador = controlador;
      mostrarCargando(consulta);

      try {
        const datos = await peticion(
          `/cats/search?q=${encodeURIComponent(consulta)}&limite=${LIMITE_RESULTADOS}`,
          { signal: controlador.signal }
        );
        if (controlador.signal.aborted || inputBusqueda.value.trim() !== consulta) return;
        renderizarResultados(datos, consulta);
      } catch (error) {
        if (error && error.name === "AbortError") return;
        if (controlador.signal.aborted || inputBusqueda.value.trim() !== consulta) return;
        if (error.status === 401) {
          manejarSesionExpirada(error);
          return;
        }
        mostrarErrorCarga(error.mensaje, () => ejecutarBusqueda(consulta));
      } finally {
        if (estado.controlador === controlador) {
          estado.controlador = null;
          ocultarSpinner();
        }
      }
    }

    function alEscribirBusqueda() {
      const valor = inputBusqueda.value.trim();
      actualizarBotonLimpiar();

      clearTimeout(estado.temporizador);
      estado.temporizador = null;

      // Si había una petición en curso para otro término, se cancela.
      if (estado.controlador) {
        estado.controlador.abort();
        estado.controlador = null;
        ocultarSpinner();
      }

      if (valor.length === 0) {
        cargarCatalogo();
        return;
      }
      if (valor.length < 2) {
        mostrarSugerenciaCorta();
        return;
      }

      // Debounce: espera una pausa breve antes de consultar al backend.
      estado.temporizador = setTimeout(() => {
        estado.temporizador = null;
        ejecutarBusqueda(valor);
      }, RETARDO_BUSQUEDA_MS);
    }

    inputBusqueda.addEventListener("input", alEscribirBusqueda);

    formBusqueda.addEventListener("submit", (evento) => {
      evento.preventDefault();
      const valor = inputBusqueda.value.trim();
      clearTimeout(estado.temporizador);
      estado.temporizador = null;

      if (valor.length === 0) {
        cargarCatalogo();
      } else if (valor.length < 2) {
        mostrarSugerenciaCorta();
      } else {
        ejecutarBusqueda(valor);
      }
    });

    btnLimpiar.addEventListener("click", () => {
      inputBusqueda.value = "";
      actualizarBotonLimpiar();
      cargarCatalogo();
      inputBusqueda.focus();
    });

    inputBusqueda.addEventListener("keydown", (evento) => {
      if (evento.key === "Escape" && inputBusqueda.value !== "") {
        evento.preventDefault();
        inputBusqueda.value = "";
        actualizarBotonLimpiar();
        cargarCatalogo();
      }
    });

    for (const chip of document.querySelectorAll(".chip-sugerencia")) {
      chip.addEventListener("click", () => {
        const consulta = chip.dataset.consulta || "";
        inputBusqueda.value = consulta;
        actualizarBotonLimpiar();
        clearTimeout(estado.temporizador);
        estado.temporizador = null;
        ejecutarBusqueda(consulta);
        inputBusqueda.focus();
      });
    }

    // =====================================================================
    // Arranque: si hay un token guardado se valida contra /auth/me
    // =====================================================================
    async function iniciar() {
      actualizarReglasPassword();
      activarPestana("login", { limpiarAlerta: true, enfocar: false });
      iniciarSlideshowLogin();

      if (!estado.token) {
        mostrarVistaAuth();
        return;
      }

      try {
        const usuario = await peticion("/auth/me");
        estado.usuario = usuario;
        entrarAVistaPrincipal();
      } catch (error) {
        estado.token = null;
        borrarToken();
        mostrarVistaAuth();
        if (error.status === 401) {
          mostrarAlerta("info", error.mensaje || t("err_session_expired"));
        } else if (error.status === 0) {
          mostrarAlerta("error", error.mensaje);
        }
      }
    }

    iniciar();

    

    // Actualiza textos dinámicos y slideshow al cambiar entre ES / EN en vivo
    window.addEventListener("idiomaCambiado", () => {
      document.title = vistaPrincipal.hidden ? t("title_auth") : t("title_main");
      ocultarAlerta();
      actualizarCoincidencia();
      if (!vistaAuth.hidden && SLIDES_LOGIN[slideshow.indice]) {
        actualizarTextoSlide(SLIDES_LOGIN[slideshow.indice]);
      }
      if (!vistaPrincipal.hidden) {
        const q = inputBusqueda.value.trim();
        if (q.length >= 2) ejecutarBusqueda(q);
        else if (q.length === 0) cargarCatalogo();
        else mostrarSugerenciaCorta();
      }
    });