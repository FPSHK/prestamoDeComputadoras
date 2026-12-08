# Préstamo de computadoras

Proyecto final de COMP 2053 (Fullstack Development), Universidad Interamericana de Puerto Rico — Recinto de Arecibo.

Repositorio: https://github.com/FPSHK/prestamoDeComputadoras

## Equipo

- Jadriel Centeno — T4 (personas), T6 (crear reserva), T10 (resumen)
- Janiel Valentín — T3 (configuración, conexión, errores, catálogo de recursos), T5 (disponibilidad), T9 (listado, filtro y cancelación), T7 (formulario accesible y filtro en el frontend)

## Variante elegida

**Préstamo de computadoras.** Una persona reserva una computadora por bloques de una hora, de 8:00 a.m. a 5:00 p.m. (hora de Puerto Rico), desde hoy hasta los próximos 30 días. Las tres tablas son `personas`, `recursos` (las computadoras) y `reservas`, con restricciones `UNIQUE` en `reservas` para que no se pueda doblar-reservar ni una computadora ni una persona en el mismo bloque.

## Stack

Flask 3 + Flask-SQLAlchemy + MySQL/MariaDB en el backend, HTML/CSS/JavaScript (sin frameworks de frontend) en el cliente, `pytest` para las pruebas.

## Cómo instalarlo y correrlo

1. Clona el repositorio y entra a la carpeta `codigo/`.
2. Crea un entorno virtual e instala las dependencias:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # en Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Crea la base de datos con el script de `sql/equipos.sql` (requiere MySQL/MariaDB corriendo localmente):
   ```bash
   mysql -u root -p < sql/equipos.sql
   ```
4. Copia `.env.example` a `.env` y ajusta `DB_USER` / `DB_PASSWORD` según tu instalación local:
   ```bash
   cp .env.example .env
   ```
5. Corre la aplicación:
   ```bash
   flask --app app:create_app run --debug
   ```
   y abre `http://127.0.0.1:5000/` en el navegador.

## Cómo correr las pruebas

```bash
cd codigo
pytest tests/ -v
```

Las pruebas usan SQLite en memoria (no tocan la base de datos real) y cubren las rutas de ambos integrantes: `tests/test_app.py` (flujo general e integración) y `tests/test_janiel.py` (disponibilidad, listado, filtro y cancelación).

## Documentación y entrega

- Bocetos y requisitos: [`documentacion/`](documentacion/)
- Bitácora del equipo: [`plantillas/Bitacora_equipo.md`](plantillas/Bitacora_equipo.md)
- Ficha de entrega: [`plantillas/Ficha_entrega.md`](plantillas/Ficha_entrega.md)

## Fuentes y limitaciones

Jadriel usó un tutor de IA (Claude) para depurar y revisar su parte del frontend (`static/app.js`), línea por línea, corrigiendo errores que él mismo introdujo al escribirlo (nombres de propiedades, variables sin declarar, parámetros mal nombrados). El código final fue escrito y entendido por Jadriel; el detalle de ese proceso está documentado en su evidencia individual de la bitácora.
