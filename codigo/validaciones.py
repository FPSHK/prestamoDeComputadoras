"""T3 · Funciones de validación. Se escriben una sola vez y las usan todas las rutas."""
import re
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from flask import request

ZONA = ZoneInfo("America/Puerto_Rico")
HORAS = range(8, 17)  # 08:00 ... 16:00 -> nueve bloques de 60 minutos


class EntradaInvalida(ValueError):
    """Se convierte en una respuesta 400 con mensaje (ver errorhandler en app.py)."""


def ahora():
    # Hora local de Puerto Rico sin zona, igual que lo que guarda la columna DATETIME.
    return datetime.now(ZONA).replace(tzinfo=None)


def limites(dia):
    """Medianoche de `dia` y medianoche del día siguiente (rango semiabierto)."""
    desde = datetime.combine(dia, time.min)
    return desde, desde + timedelta(days=1)


def datos_json():
    if not request.is_json:
        raise EntradaInvalida("Envía JSON con Content-Type application/json.")
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        raise EntradaInvalida("El cuerpo debe ser un objeto JSON válido.")
    return datos


def texto(datos, campo, minimo, maximo):
    valor = datos.get(campo)
    if not isinstance(valor, str) or not minimo <= len(valor.strip()) <= maximo:
        raise EntradaInvalida(f"{campo}: escribe entre {minimo} y {maximo} caracteres.")
    return valor.strip()


def entero(valor, campo):
    # Rechaza true/false, vacío, decimales, ceros a la izquierda y números enormes.
    if isinstance(valor, bool) or not re.fullmatch(r"[1-9][0-9]{0,9}", str(valor)):
        raise EntradaInvalida(f"{campo}: selecciona una opción válida.")
    return int(valor)


def fecha_valida(valor):
    if not isinstance(valor, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor):
        raise EntradaInvalida("fecha: usa el formato AAAA-MM-DD.")
    try:
        dia = date.fromisoformat(valor)
    except ValueError:
        raise EntradaInvalida("fecha: usa el formato AAAA-MM-DD.") from None
    hoy = ahora().date()
    if not hoy <= dia <= hoy + timedelta(days=30):
        raise EntradaInvalida("fecha: elige desde hoy hasta los próximos 30 días.")
    return dia


def hora_valida(valor):
    if valor not in [f"{h:02d}:00" for h in HORAS]:
        raise EntradaInvalida("hora: selecciona un bloque entre 08:00 y 16:00.")
    return valor


def email_valido(datos, campo="email"):
    correo = texto(datos, campo, 5, 120).lower()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", correo):
        raise EntradaInvalida(f"{campo}: escribe una dirección como nombre@example.org.")
    return correo
