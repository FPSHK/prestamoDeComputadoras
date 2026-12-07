# T1 · Requisitos y boceto — Préstamo de Computadoras

Proyecto final de COMP2053 Fullstack Development. Variante **equipos** (`sql/equipos.sql`, `PROYECTO=equipos`, `DB_NAME=fullstack_equipos`).

Integrantes: Janiel Valentín (ALLTRIU) y Jadriel Centeno (FPSHK).
Responsable de esta tarea: Janiel. Revisa: Jadriel.

## 1. Historia de usuario

Como **Operador**, quiero **reservar una computadora para un estudiante en una hora disponible**, para **evitar asignaciones duplicadas**.

### Criterios de aceptación

- Al crear la reserva se agrega **una fila nueva** en la tabla `reservas`.
- La pantalla muestra una **confirmación** sin recargar la página.
- La hora reservada queda **bloqueada**: ya no aparece como disponible para esa computadora.

## 2. Reglas del sistema

| Regla | Detalle |
|---|---|
| Duración | Cada reserva dura exactamente 60 minutos. |
| Horario | Comienza en una hora exacta entre las 08:00 y las 16:00. La última termina a las 17:00. |
| Fechas | Desde hoy hasta hoy + 30 días, inclusive. Solo bloques que todavía no han comenzado. |
| Zona horaria | Hora de Puerto Rico. La interfaz no convierte horas con la zona del navegador. |
| Computadora | Admite una reserva por hora. |
| Persona | Admite una reserva por hora, aunque intente elegir otra computadora. |
| Correo | Se recorta y se pasa a minúsculas antes de guardar. No puede repetirse. Máximo 120 caracteres. |
| Nombre | De 2 a 80 caracteres. |
| Motivo | De 5 a 200 caracteres. |
| Cancelación | Se pide confirmación. Elimina la fila de `reservas`, libera el bloque y actualiza el resumen. Solo se cancela una reserva que no ha comenzado. |
| Resumen | Cuenta las reservas registradas para la fecha elegida. Capacidad del día = computadoras × 9 bloques. Porcentaje = reservas ÷ capacidad × 100, a un decimal. |

Quien aparece en `personas` es el solicitante, no una cuenta con inicio de sesión. Por eso no hay autenticación y la base tiene exactamente tres tablas: `personas`, `recursos` (computadoras) y `reservas`.

## 3. Flujo de una reserva

1. El operador llena el formulario en el navegador.
2. JavaScript envía los datos con `fetch` en formato JSON.
3. Una ruta de Flask recibe la solicitud.
4. El servidor valida los datos.
5. SQLAlchemy abre una transacción e inserta la fila en MySQL.
6. El servidor responde **201** (o un código de error).
7. La pantalla actualiza la lista, los horarios y el resumen sin recargar.

## 4. Pantallas (boceto dibujado a mano a partir de una guía de referencia)

### Pantalla 1 · Registrar una persona
Nombre y correo, botón «Registrar», mensaje de éxito y mensaje de error.

![Boceto de la pantalla 1: registrar una persona](boceto-1-registro.jpg)

### Pantalla 2 · Crear una reserva
Persona, computadora, día de la reserva, ver horarios libres, horario (dura 1 hora) y motivo.

![Boceto de la pantalla 2: crear una reserva](boceto-2-reserva.jpg)

### Pantalla 3 · Consultar y cancelar
Actualizar lista y resumen, filtro por computadora (muestra identificador y tipo), resumen del día, lista de reservas y botón cancelar con confirmación.

![Boceto de la pantalla 3: consultar y cancelar](boceto-3-lista.jpg)

## 5. Respuestas esperadas de la API

| Código | Cuándo |
|---|---|
| 201 | Persona o reserva creada. |
| 204 | Reserva cancelada. |
| 400 | Datos inválidos: hora fuera de rango, fecha pasada, motivo vacío, JSON mal formado. |
| 404 | Persona, computadora o reserva que no existe. |
| 409 | Computadora ocupada, persona ocupada o correo repetido. |
| 503 | Falla de la base de datos (mensaje general, detalles solo en la terminal). |

Los mensajes de error dicen qué ocurrió y cómo continuar, sin depender solo del color. Si el envío falla, el formulario conserva lo que la persona escribió.

## 6. Fuera de alcance

- Inicio de sesión y roles.
- Pantalla para administrar el catálogo de computadoras (se administra con el SQL inicial).
- Historial de cancelaciones o estado de entrega.
- Reservas en horas que no sean exactas o con duración variable.

## 7. Acuerdos pendientes (para que Jadriel revise)

- Mantener los **IDs del HTML de la referencia** (`form-persona`, `persona`, `recurso`, `fecha`, `hora`, `motivo`, `crear-reserva`, `reservas`, `resumen`) y agregar solo el nuevo `filtro-recurso`. Así no hay que reescribir `static/app.js`. El campo del correo se llama `email`.
- Asignar `GET /api/personas` a T4 (Jadriel) y `GET /api/recursos` a T3 (Janiel).
- Cambiar los textos del formulario para que se entiendan: "Día de la reserva" (en vez de "Fecha"), "Ver horarios libres" (en vez de "Consultar horarios") y "Horario (dura 1 hora)" (en vez de "Hora de inicio"), mostrando cada opción como un rango, por ejemplo "8:00 a.m. – 9:00 a.m.". Solo cambia el texto visible; los `id` y los valores que se envían a la API no cambian.
- Agregar una cuarta computadora en `sql/equipos.sql` (T2, Jadriel).
