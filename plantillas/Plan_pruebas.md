# Registro de pruebas

Proyecto, motor y versión: Préstamo de computadoras (variante "equipos") — MariaDB 10.11.14 (igual o posterior a la recomendada en la guía, MariaDB 10.11+)
Python y dependencias: Python 3.13, `requirements.txt` del repo (Flask 3.1.2, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.44, PyMySQL 1.1.2)
Fecha, navegador y tamaño de pantalla: 2026-12-08 — Chromium (vía Playwright); se probó a ancho de escritorio normal y a 360px (P10)
Responsables: Jadriel Centeno y Janiel Valentin

| ID | Datos o acciones | Esperado | Observado | Pasó o pendiente | Evidencia | Responsable |
|---|---|---|---|---|---|---|
| P1 | Ejecutar `sql/equipos.sql` en una base MariaDB 10.11 nueva | Exactamente 3 tablas y catálogo correcto | `SHOW TABLES` → `personas`, `recursos`, `reservas`; 2 personas y 4 recursos (Windows/Linux/Linux/MacOS) sembrados | Pasó | Consulta SQL directa | Jadriel |
| P2 | Crear persona y reserva; recargar la página (F5) | Datos conservados | La reserva siguió visible en `#reservas` después de recargar y re-seleccionar la fecha | Pasó | Prueba con navegador (Playwright) | Jadriel |
| P3 | Repetir el mismo correo con mayúsculas distintas (`PRUEBA.P3@EXAMPLE.ORG` vs `prueba.p3@example.org`) | 409 y ninguna persona adicional | 201 en el primero, 409 en el segundo | Pasó | Petición HTTP directa a `/api/personas` | Jadriel |
| P4 | Misma hora y recurso, otra persona | 409 y una sola reserva en ese bloque | 201 luego 409; `GET /api/reservas` devolvió 1 sola fila | Pasó | Petición HTTP directa a `/api/reservas` | Jadriel |
| P5 | Misma persona y hora, otro recurso | 409 | 409 | Pasó | Petición HTTP directa | Jadriel |
| P6 | Hora 09:30 (no en punto), hora ya pasada, fecha a 40 días (fuera del límite de 30) | 400 y sin insertar en los tres casos | 400, 400, 400 | Pasó | Petición HTTP directa | Jadriel |
| P7 | Motivo vacío, `recurso_id` inexistente (999), cuerpo no JSON | 400, 404, 400 | 400, 404, 400 | Pasó | Petición HTTP directa | Jadriel |
| P8 | Cancelar una reserva futura y volver a consultar | 204; bloque libre; conteo reducido | 204; el bloque pasó de "Ocupado" a "Disponible"; listado quedó en 0 filas | Pasó | Petición HTTP directa | Jadriel |
| P9 | Dos reservas el mismo día, luego cancelar una | Conteos y porcentaje exactos | Con 4 computadoras × 9 bloques = 36 bloques/día: total 2 (5.6 %) → total 1 tras cancelar | Pasó | Petición HTTP directa | Jadriel |
| P10 | Tab/Enter, zoom 200 %, pantalla de 360px | Controles utilizables y foco visible | A 360px no hay scroll horizontal; Tab mueve el foco a `#email` con contorno visible; Enter envía el formulario; a 200 % de zoom tampoco hay scroll horizontal y el botón sigue visible | Pasó | Prueba con navegador (Playwright) | Jadriel |
| P11 | Dos clientes envían casi simultáneamente la misma hora y recurso (dos hilos en paralelo) | Una 201 y otra 409; una sola fila | `[201, 409]`; `GET /api/reservas` devolvió 1 sola fila | Pasó | Dos peticiones HTTP concurrentes (hilos) | Jadriel |
| P12 | Detener Flask e intentar enviar una reserva | Mensaje comprensible; datos del formulario conservados | Mostró "No hay conexión con el servidor. Verifica que Flask esté corriendo."; el motivo escrito no se borró (nota: el `<select>` de hora sí se reinicia, porque el código vuelve a consultar horarios automáticamente después del intento fallido) | Pasó | Prueba con navegador, servidor detenido a mitad de flujo | Jadriel |
| P13 | Motivo con el texto literal `<b>prueba</b>` | Se ve literalmente; no se interpreta como HTML | Se guardó y se devolvió exactamente como `<b>prueba</b>` (texto, no etiqueta renderizada) | Pasó | Petición HTTP directa + revisión del campo `textContent` en `app.js` | Jadriel |
| P14 | Crear una reserva válida justo después de un 409 | 201; sesión utilizable tras el rollback | 409 en el intento chocado, 201 en el siguiente intento con otra hora | Pasó | Petición HTTP directa | Jadriel |
| Prueba propia | `tests/test_janiel.py::test_pagina_principal_incluye_filtro` — confirma que la página incluye el filtro por computadora (`id="filtro-recurso"` y el texto "Filtrar por computadora") | La página debe tener el control de filtro | Pasa (parte de los 39 tests de `pytest`) | Pasó | `pytest tests/ -v` | Janiel (autor de la prueba) |

## Defecto encontrado

No se encontraron defectos nuevos en esta corrida contra MariaDB real — los 14 casos (P1–P14) y los 39 tests automáticos pasaron. El único defecto relevante de este ciclo ya fue corregido antes de esta prueba: `codigo/static/app.js` usaba `turnoHorarios`/`turnoLista` sin declararlas con `let`, lo que rompía la carga de horarios y del listado apenas se abría la página.
Cómo se reprodujo: se cargó la página real con un navegador y se confirmó el error en consola (`ReferenceError: turnoLista is not defined`).
Archivo o capa implicada: `codigo/static/app.js` (frontend).
Corrección: se agregaron las dos declaraciones (`let turnoHorarios = 0; let turnoLista = 0;`) antes de su primer uso.
Prueba repetida y resultado: se repitió la carga de la página con el navegador real; ya no aparece ningún error en consola, y la matriz P1–P14 completa de este documento se corrió después de esa corrección.

## Instalación por otro integrante

Quién la hizo: Janiel Valentín, siguiendo 02-INSTALACION.md en su propia computadora (Windows, XAMPP).
Base nueva utilizada: MariaDB 10.4.32 de XAMPP, base fullstack_equipos creada con sql/equipos.sql.
Pasos del README que debieron corregirse: el README no explica cómo crear el usuario fullstack_app que usa .env.example (hubo que ejecutar CREATE USER y GRANT SELECT, INSERT, DELETE sobre fullstack_equipos), y en XAMPP el comando mysql no está en el PATH (se usó C:\xampp\mysql\bin\mysql.exe).
Resultado del recorrido completo: la aplicación arrancó con flask run, se vieron las computadoras, y se registró una persona, se creó una reserva y se canceló, sin errores.
