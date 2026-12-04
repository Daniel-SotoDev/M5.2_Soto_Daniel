// Navegacion movil y filtro del catalogo de evidencias (JavaScript sin dependencias).
(function () {
  "use strict";

  // Menu desplegable en pantallas pequenas
  var boton = document.querySelector(".menu-boton");
  var menu = document.getElementById("menu-principal");
  if (boton && menu) {
    boton.addEventListener("click", function () {
      var abierto = menu.classList.toggle("abierto");
      boton.setAttribute("aria-expanded", abierto ? "true" : "false");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.classList.contains("abierto")) {
        menu.classList.remove("abierto");
        boton.setAttribute("aria-expanded", "false");
        boton.focus();
      }
    });
  }

  // Abre el bloque <details> al llegar con un enlace a una seccion interna
  function abrirDestino() {
    if (!location.hash) return;
    var destino = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (destino && destino.tagName === "DETAILS") destino.open = true;
  }
  window.addEventListener("hashchange", abrirDestino);
  abrirDestino();

  // Expandir o contraer todas las secciones de la pagina
  var bloques = document.querySelectorAll("details.bloque");
  function fijarTodos(abrir) {
    bloques.forEach(function (d) { d.open = abrir; });
  }
  document.querySelectorAll("[data-expandir]").forEach(function (b) {
    b.addEventListener("click", function () {
      var abrir = b.getAttribute("aria-pressed") !== "true";
      fijarTodos(abrir);
      b.setAttribute("aria-pressed", abrir ? "true" : "false");
      b.textContent = abrir ? "Contraer todas las secciones" : "Expandir todas las secciones";
    });
  });
  if (/[?&]expandir=1/.test(location.search)) fijarTodos(true);

  // Filtro del catalogo por unidad y tipo de archivo
  var catalogo = document.getElementById("catalogo");
  if (!catalogo) return;
  var filas = catalogo.querySelectorAll("tbody tr");
  var contador = document.getElementById("contador");
  var estado = { unidad: "todas", tipo: "todos" };

  function aplicar() {
    var visibles = 0;
    filas.forEach(function (fila) {
      var ok = (estado.unidad === "todas" || fila.dataset.unidad === estado.unidad) &&
               (estado.tipo === "todos" || fila.dataset.tipo === estado.tipo);
      fila.hidden = !ok;
      if (ok) visibles++;
    });
    if (contador) contador.textContent = visibles + " de " + filas.length + " archivos";
  }

  document.querySelectorAll(".filtros").forEach(function (grupo) {
    var campo = grupo.dataset.campo;
    grupo.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      grupo.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
      b.setAttribute("aria-pressed", "true");
      estado[campo] = b.dataset.valor;
      aplicar();
    });
  });
  aplicar();
})();
