"use strict";
/**
 * app.js · Préstamo de computadoras.
 *
 * Conecta el HTML con las rutas de la API (Flask). Las funciones están
 * agrupadas por tarea para que sea fácil ubicar cada pieza:
 *   - Registro de persona            -> T4  (Jadriel)
 *   - Horarios disponibles           -> T5  (ruta de Janiel)
 *   - Crear reserva                  -> T6  (Jadriel)
 *   - Listado, filtro y cancelación  -> T9  (rutas de Janiel)
 *   - Resumen del día                -> T10 (Jadriel)
 */

// ---------- Utilidades generales ----------
const $ = (id) => document.getElementById(id);

/** Escribe un mensaje de éxito o de error en los párrafos reservados para eso. */
function informar(texto, esError = false) {
  $("mensaje").textContent = esError ? "" : texto;
  $("error").textContent = esError ? texto : "";
  if (esError) $("error").focus();
}

/** Centraliza fetch(): revisa conexión, código de estado y cuerpo JSON. */
async function api(url, opciones = {}) {
  let respuesta;
  try {
    respuesta = await fetch(url, opciones);
  } catch {
    throw new Error("No hay conexión con el servidor. Verifica que Flask esté corriendo.");
  }
  if (respuesta.status === 204) return null; // cancelación: no hay cuerpo que leer
  const datos = await respuesta.json();
  if (!respuesta.ok) throw new Error(datos.error || "No se pudo completar la solicitud.");
  return datos;
}

/** Atajo para los POST que envían JSON. */
function enviar(url, datos) {
  return api(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
}

// Contadores para descartar respuestas que llegan tarde: si el usuario cambia
// de computadora o de fecha varias veces seguidas antes de que la red responda,
// solo importa la última solicitud que se hizo.
let turnoHorarios = 0;
let turnoLista = 0;

// ---------- T4 · Registro de persona ----------
async function cargarPersonas(seleccionActual = $("persona").value) {
  const personas = await api("/api/personas");
  $("persona").replaceChildren(new Option("Selecciona una persona", ""));
  for (const p of personas) {
    $("persona").add(new Option(`${p.nombre} (${p.email})`, p.id));
  }
  $("persona").value = seleccionActual;
}

$("form-persona").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const boton = evento.submitter;
  boton.disabled = true;
  try {
    const persona = await enviar("/api/personas", {
      nombre: $("nombre").value,
      email: $("email").value,
    });
    await cargarPersonas(String(persona.id)); // la deja seleccionada en la pantalla 2
    $("form-persona").reset();
    informar("Persona registrada y seleccionada en el paso 2.");
    $("persona").focus();
  } catch (error) {
    informar(error.message, true);
  } finally {
    boton.disabled = false;
  }
});

// ---------- T5 · Horarios disponibles (ruta de Janiel) ----------
async function cargarHorarios() {
  const turno = ++turnoHorarios;
  $("hora").disabled = true;
  $("crear-reserva").disabled = true;
  $("hora").replaceChildren(new Option("Selecciona computadora y día", ""));

  if (!$("recurso").value || !$("fecha").value) return;

  $("ayuda-hora").textContent = "Consultando horarios…";
  try {
    const params = new URLSearchParams({ recurso_id: $("recurso").value, fecha: $("fecha").value });
    const bloques = await api(`/api/disponibilidad?${params}`);
    if (turno !== turnoHorarios) return; // llegó tarde, ya no aplica

    $("hora").replaceChildren(new Option("Selecciona una hora disponible", ""));
    for (const bloque of bloques) {
      const opcion = new Option(`${bloque.hora} — ${bloque.estado}`, bloque.hora);
      opcion.disabled = !bloque.disponible;
      $("hora").add(opcion);
    }
    const hayDisponibles = bloques.some((b) => b.disponible);
    $("hora").disabled = !hayDisponibles;
    $("crear-reserva").disabled = !hayDisponibles;
    $("ayuda-hora").textContent = hayDisponibles
      ? "Cada bloque dura una hora."
      : "No quedan horarios libres. Prueba otra fecha o computadora.";
  } catch (error) {
    if (turno === turnoHorarios) {
      $("ayuda-hora").textContent = "No se pudieron cargar los horarios.";
      throw error;
    }
  }
}

// ---------- T6 · Crear reserva ----------
$("form-reserva").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  $("crear-reserva").disabled = true;
  try {
    const reserva = await enviar("/api/reservas", {
      persona_id: $("persona").value,
      recurso_id: $("recurso").value,
      fecha: $("fecha").value,
      hora: $("hora").value,
      motivo: $("motivo").value,
    });
    informar(`Reserva ${reserva.id} creada. Revisa la pantalla 3.`);
    $("motivo").value = "";
    await cargarLista();
  } catch (error) {
    informar(error.message, true);
  } finally {
    try {
      await cargarHorarios(); // la hora elegida ya no está libre
    } catch (error) {
      informar(error.message, true);
    }
  }
});

// ---------- T9 · Listado, filtro y cancelación (rutas de Janiel) ----------
async function cargarLista() {
  const turno = ++turnoLista;
  const fecha = $("fecha").value;

  const paramsReservas = new URLSearchParams({ fecha });
  if ($("filtro-recurso").value) paramsReservas.set("recurso_id", $("filtro-recurso").value);
  const paramsResumen = new URLSearchParams({ fecha }); // el resumen siempre es de todas las computadoras

  const [reservas, resumen] = await Promise.all([
    api(`/api/reservas?${paramsReservas}`),
    api(`/api/resumen?${paramsResumen}`),
  ]);
  if (turno !== turnoLista) return; // llegó tarde, ya no aplica

  $("resumen").textContent =
    `${resumen.fecha}: ${resumen.total} reservas de ${resumen.capacidad} bloques diarios (${resumen.porcentaje} %).`;

  $("por-recurso").replaceChildren();
  for (const fila of resumen.por_recurso) {
    const item = document.createElement("li");
    item.textContent = `${fila.recurso}: ${fila.reservas} reservas`;
    $("por-recurso").append(item);
  }

  $("reservas").replaceChildren();
  if (!reservas.length) {
    const item = document.createElement("li");
    item.textContent = "No hay reservas para esta fecha.";
    $("reservas").append(item);
    return;
  }
  for (const reserva of reservas) {
    $("reservas").append(crearFilaReserva(reserva));
  }
}

/** Arma el <li> de una reserva, con su botón de cancelar. */
function crearFilaReserva(reserva) {
  const item = document.createElement("li");

  const titulo = document.createElement("p");
  titulo.textContent = `#${reserva.id} · ${reserva.inicio.replace("T", " ")} · ${reserva.recurso} · ${reserva.persona}`;

  const detalle = document.createElement("p");
  detalle.textContent = reserva.motivo; // texto plano: nunca se inserta como HTML

  const boton = document.createElement("button");
  boton.type = "button";
  boton.textContent = `Cancelar reserva ${reserva.id}`;
  boton.addEventListener("click", () => cancelarReserva(reserva.id, boton));

  item.append(titulo, detalle, boton);
  return item;
}

async function cancelarReserva(id, boton) {
  if (!window.confirm(`¿Cancelar la reserva ${id}? Se eliminará y se liberará su hora.`)) return;
  boton.disabled = true;
  try {
    await api(`/api/reservas/${id}`, { method: "DELETE" });
    informar(`Reserva ${id} cancelada.`);
    await Promise.all([cargarLista(), cargarHorarios()]);
    $("titulo-lista").focus();
  } catch (error) {
    informar(error.message, true);
    boton.disabled = false;
  }
}

// ---------- Eventos que conectan las pantallas entre sí ----------
$("recurso").addEventListener("change", () => cargarHorarios().catch((e) => informar(e.message, true)));
$("ver-horarios").addEventListener("click", () => cargarHorarios().catch((e) => informar(e.message, true)));

$("fecha").addEventListener("change", () => {
  $("reservas").replaceChildren();
  $("por-recurso").replaceChildren();
  $("resumen").textContent = "Cargando fecha seleccionada…";
  Promise.all([cargarHorarios(), cargarLista()]).catch((e) => informar(e.message, true));
});

$("filtro-recurso").addEventListener("change", () => cargarLista().catch((e) => informar(e.message, true)));
$("actualizar").addEventListener("click", () => cargarLista().catch((e) => informar(e.message, true)));

// ---------- Arranque ----------
async function iniciar() {
  const recursos = await api("/api/recursos");
  for (const recurso of recursos) {
    $("recurso").add(new Option(`${recurso.nombre} — ${recurso.categoria}`, recurso.id));
    $("filtro-recurso").add(new Option(`${recurso.nombre} — ${recurso.categoria}`, recurso.id));
  }
  await Promise.all([cargarPersonas(), cargarLista()]);
}
iniciar().catch((error) => informar(error.message, true));
