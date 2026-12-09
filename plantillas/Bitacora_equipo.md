# Bitácora del equipo

Proyecto elegido: Préstamo de computadoras (variante "equipos")
Integrantes y letras A B C: A = Jadriel Centeno · B = Janiel Valentín
Acuerdos de comunicación y revisión: Whatsapp para comunicación y Github para revisión 

| Tarea | Responsable | Revisor | Esfuerzo previsto | Evidencia o archivo | Estado |
|---|---|---|---|---|---|
| T1 — Requisitos y boceto | B | <!-- quién revisó --> | 3 | `documentacion/requisitos.md`, bocetos (commit `cf9bab3`) | Hecho |
| T2 — Modelo y SQL | B | <!-- quién revisó --> | 3 | Integrado dentro de T3 (`codigo/models.py`, `codigo/sql/equipos.sql`) | Hecho |
| T3 — Configuración y conexión | B | <!-- quién revisó --> | 3 | `codigo/app.py` (config/errores), `codigo/validaciones.py` (commit `f8f0730`) | Hecho |
| T4 — Captura de personas | A | B (Janiel) | 3 | Ruta `POST /api/personas` en `codigo/app.py`, pantalla 1 | Hecho |
| T5 — Disponibilidad | B | <!-- quién revisó --> | 3 | Ruta `GET /api/disponibilidad`, `tests/test_janiel.py` | Hecho |
| T6 — Crear reservas | A | B (Janiel) | 3 | Ruta `POST /api/reservas` en `codigo/app.py` | Hecho |
| T7 — Formulario y accesibilidad | B | <!-- quién revisó --> | 3 | `codigo/templates/index.html`, `codigo/static/styles.css` (commit `000c8f8`) | Hecho |
| T8 — Integración AJAX (frontend) | A | Tutor de IA (Claude), en depuración guiada; y B (Janiel), `cargarLista()` | 3 | `codigo/static/app.js` (commit `72a992e`) | Hecho |
| T9 — Listado, filtro y cancelación | B (rutas) y A (conexión del filtro en el frontend) | <!-- quién revisó --> | 3 | Ruta en `codigo/app.py`, `cargarLista()` en `app.js`, `tests/test_janiel.py::test_pagina_principal_incluye_filtro` | Hecho |
| T10 — Resumen y pruebas | A (ruta) y ambos (pruebas) | B (Janiel) | 3 | Ruta `GET /api/resumen`, `tests/test_app.py`, `tests/test_janiel.py` | Hecho |
| T11 — Instalación y PowerPoint | A (README) y B (PowerPoint) | <!-- quién revisó --> | 3 | `README.md`, `presentacion/resumen.pptx` | En progreso |
| T12 — Guion y edición de video | <!-- quién --> | <!-- quién revisó --> | 3 | — | Pendiente |

## Cierre de cada encuentro

En la etapa 1, incluyan las capturas de pantalla, describan qué tareas realizaron y qué acordaron. Indiquen qué script SQL usarán en la etapa 2.

Fecha: 2026-12-07 / 2026-12-08
Terminado y comprobación que pasó: Se completó y depuró `codigo/static/app.js` (T8) desde cero, pieza por pieza, con revisión de un tutor de IA. Se agregó el filtro por computadora en `index.html` (T7, Janiel) y se conectó en `app.js` (Jadriel). Se corrigió el fixture de `tests/test_app.py` (patch de `validaciones.ahora` en vez de `app.ahora`) y el `.env.example` (variante `equipos` en vez de `salas`). Los 39 tests de `pytest` pasan, y se verificó el flujo completo (registrar persona, ver horarios, crear reserva, filtrar, cancelar) con un servidor real y un navegador, sin errores de consola.
Bloqueo y mensaje observado: Bugs encontrados y corregidos en `app.js` durante la depuración: `dpcument`/`getelementById` mal escritos, uso de la clase global `URL` en vez del parámetro `url`, propiedad `bdu` en vez de `body`, `$("persona").addEventListener(...)` en vez de `.add(...)`, falta de `finally` para reactivar botones, `reservas.lenght` (typo), variable `recursos` nunca declarada (usaba `recurso` singular en el `for`), y `turnoHorarios`/`turnoLista` usadas sin declarar con `let`. Todos verificados con pruebas reales antes y después de cada corrección.
Cambio acordado en la distribución: Ninguno — se mantuvo la distribución original de T3/T5/T9/T7 (Janiel) y T4/T6/T8/T10 (Jadriel).
Archivo y siguiente acción para retomar: `codigo/static/app.js` ya quedó terminado. Sigue: llenar README del equipo, completar T11 (PowerPoint) y T12 (video), y coordinar con Janiel su evidencia individual en esta bitácora.

## Evidencia individual

Nombre: Jadriel Centeno
Código que implementé y decisión que tomé: Reescribí `codigo/static/app.js` desde cero (sin copiar un borrador dado), organizándolo en bloques por tarea (T4, T5, T6, T9, T10) con funciones nombradas según lo que hacen (`cargarPersonas`, `cargarHorarios`, `cargarLista`, `cancelarReserva`). Decidí centralizar todas las llamadas a la API en una sola función `api()` que distingue entre falla de red y error del servidor, y usar un patrón de "turno" (`turnoHorarios`/`turnoLista`) para descartar respuestas tardías cuando el usuario cambia de computadora o de fecha varias veces seguidas.
Contribución que revisé y observación realizada: Revisé archivos html y css del comapañero
Conexión que puedo explicar entre dos capas: Cómo el frontend (`app.js`) nunca habla con la base de datos directamente — solo llama a las rutas de Flask (`/api/...`), y es la Data Layer (SQLAlchemy en `models.py`, usada desde `app.py`) la que traduce esas solicitudes en consultas a MySQL. Por ejemplo, `cargarLista()` en `app.js` solo pide `/api/reservas?fecha=...&recurso_id=...`; es la ruta `listar_reservas()` en `app.py` la que arma la consulta SQLAlchemy con `select(Reserva).where(...)`.
Prueba que diseñé o ejecuté y resultado: Verifiqué cada función de `app.js` por separado antes de integrarla (con casos de éxito, de fecha/computadora vacías, y de fallas de red), y al final corrí los 39 tests de `pytest` (todos verdes) más una prueba manual del flujo completo — registrar persona, ver horarios, crear reserva, filtrar por computadora, cancelar — contra un servidor Flask real, sin errores de consola.

---

Nombre: Janiel Valentín
Código que implementé y decisión que tomé: Implementé T3 (GET /api/recursos), T5 (GET /api/disponibilidad, cada bloque devuelve el estado Pasó, Ocupado o Disponible) y T9 (GET /api/reservas con recurso_id opcional y DELETE /api/reservas/<id>, que solo cancela reservas que no han comenzado), además de T7 (index.html y styles.css) y T1 (requisitos y bocetos). Decisión: mantener los id del HTML de la referencia y agregar solo filtro-recurso, para que app.js siguiera funcionando. Cambié los textos confusos a «Día de la reserva», «Ver horarios libres» y «Horario (dura 1 hora)». En app.py ajusté el motivo mínimo de 3 a 5 caracteres, porque la guía pide de 5 a 200.
Contribución que revisé y observación realizada: Revisé cargarLista() en el app.js de Jadriel (commit 72a992e). Observación: el filtro se manda solo a /api/reservas (paramsReservas con recurso_id) y el resumen usa paramsResumen sin recurso_id, así que sigue contando todas las computadoras, como acordamos. También revisé su código de T4, T6 y T10 al integrarlo en app.py y ajusté el mínimo del motivo.Conexión que puedo explicar entre dos capas: El filtro por computadora. Al elegir una computadora en filtro-recurso (HTML), app.js llama con fetch a GET /api/reservas?fecha=AAAA-MM-DD&recurso_id=N. La ruta de Flask lee recurso_id, agrega WHERE recurso_id = N a la consulta de SQLAlchemy y MySQL devuelve solo esas filas, que app.js dibuja en la lista. Prueba que diseñé o ejecuté y resultado: tests/test_janiel.py (16 pruebas: disponibilidad con los tres estados, listado y filtro, cancelación de una reserva futura y rechazo de una pasada, y página con filtro-recurso). También adapté el fixture de tests/test_app.py (validaciones.ahora en vez de app.ahora) y con eso pasan los 39 tests. Además probé a mano en MySQL (XAMPP): registrar persona, crear una reserva y cancelarla, sin errores.


