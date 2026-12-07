"""Aplicación Flask · Préstamo de computadoras.

Partes de Janiel: T3 (configuración, conexión, errores, GET /api/recursos), T5
(disponibilidad) y T9 (listado, filtro y cancelación), más la ruta "/".
Partes de Jadriel, integradas aquí con su código: T4 (personas), T6 (crear reserva) y T10 (resumen).
"""
import os
from datetime import datetime, time, timedelta

from dotenv import load_dotenv
from flask import Flask, abort, jsonify, render_template, request
from sqlalchemy import URL, select
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.exceptions import HTTPException

import validaciones as v
from models import Persona, Recurso, Reserva, db

load_dotenv()

# Textos de la variante "equipos" (computadoras).
CONFIG = {"titulo": "Préstamo de computadoras", "recurso": "Computadora", "categoria": "Tipo de equipo"}


def create_app(test_config=None):
    app = Flask(__name__)

    # T3 · La conexión sale de variables de entorno (.env), nunca del código.
    app.config.update(
        MAX_CONTENT_LENGTH=16384,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_DATABASE_URI=URL.create(
            "mysql+pymysql",
            username=os.getenv("DB_USER", "fullstack_app"),
            password=os.getenv("DB_PASSWORD", ""),
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            database=os.getenv("DB_NAME", "fullstack_equipos"),
            query={"charset": "utf8mb4"},
        ),
    )
    if test_config:  # las pruebas reemplazan la base por SQLite en memoria
        app.config.update(test_config)
    db.init_app(app)

    # ---- Errores centralizados: siempre responden JSON ----
    @app.errorhandler(v.EntradaInvalida)
    def entrada_invalida(error):
        return jsonify(error=str(error)), 400

    @app.errorhandler(HTTPException)
    def error_http(error):
        return jsonify(error=error.description), error.code

    @app.errorhandler(SQLAlchemyError)
    def error_bd(error):
        db.session.rollback()
        app.logger.exception("Falló una operación de base de datos")  # detalle solo en la terminal
        return jsonify(error="No se pudo acceder a la base de datos. Verifica el servicio."), 503

    # ---- Página principal ----
    @app.get("/")
    def index():
        hoy = v.ahora().date()
        return render_template("index.html", config=CONFIG, hoy=hoy.isoformat(),
                               max_fecha=(hoy + timedelta(days=30)).isoformat())

    # T4
    @app.get("/api/personas")
    def personas():
        filas = db.session.scalars(select(Persona).order_by(Persona.nombre)).all()
        return jsonify([{"id": p.id, "nombre": p.nombre, "email": p.email} for p in filas])


    @app.post("/api/personas")
    def crear_persona():
        datos = v.datos_json()
        nombre = v.texto(datos, "nombre", 2, 80)
        email = v.email_valido(datos, "email")

        persona = Persona(nombre=nombre, email=email)
        db.session.add(persona)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(error="Ese correo ya esta registrado. Selecciona la persona existente."), 409

        return jsonify(id=persona.id, nombre=persona.nombre, email=persona.email), 201
    # ---- T3 · Catálogo de computadoras (llena los selectores de la página) ----
    @app.get("/api/recursos")
    def listar_recursos():
        filas = db.session.scalars(select(Recurso).order_by(Recurso.nombre)).all()
        return jsonify([{"id": r.id, "nombre": r.nombre, "categoria": r.categoria} for r in filas])

    # ---- T5 · Disponibilidad de UNA computadora en UN día ----
    @app.get("/api/disponibilidad")
    def disponibilidad():
        dia = v.fecha_valida(request.args.get("fecha"))
        recurso_id = v.entero(request.args.get("recurso_id"), "recurso_id")
        if db.session.get(Recurso, recurso_id) is None:
            return jsonify(error="La computadora no existe."), 404

        desde, hasta = v.limites(dia)
        ocupados = set(db.session.scalars(
            select(Reserva.inicio).where(Reserva.recurso_id == recurso_id,
                                         Reserva.inicio >= desde, Reserva.inicio < hasta)))
        ahora = v.ahora()

        bloques = []
        for h in v.HORAS:
            inicio = datetime.combine(dia, time(h))
            if inicio <= ahora:
                estado = "Pasó"
            elif inicio in ocupados:
                estado = "Ocupado"
            else:
                estado = "Disponible"
            bloques.append({"hora": f"{h:02d}:00", "disponible": estado == "Disponible", "estado": estado})
        return jsonify(bloques)

    # T6
    @app.post("/api/reservas")
    def crear_reserva():
        datos = v.datos_json()

        # fecha y hora llegan por separado desde el forms, pero en la tabla solo
        # esta la columna inicio (datetime). Se combinan mas abajo.
        persona_id = v.entero(datos.get("persona_id"), "persona_id")
        recurso_id = v.entero(datos.get("recurso_id"), "recurso_id")
        fecha = v.fecha_valida(datos.get("fecha"))
        hora = v.hora_valida(datos.get("hora"))
        motivo = v.texto(datos, "motivo", 5, 200)  # ajustado a 5 (regla de la guía)

        # validar que la persona y el recurso existan antes de guardar la reserva,
        # para dar 404 claro en vez de que truene por foreign key
        if db.session.get(Persona, persona_id) is None:
            abort(404, description="Esa persona no existe")
        if db.session.get(Recurso, recurso_id) is None:
            abort(404, description="Ese recurso no existe")

        hora_num = int(hora[:2])
        inicio = datetime.combine(fecha, time(hour=hora_num))

        if inicio <= v.ahora():
            raise v.EntradaInvalida("hora: selecciona un bloque futuro")

        reserva = Reserva(
            persona_id=persona_id,
            recurso_id=recurso_id,
            inicio=inicio,
            motivo=motivo,
        )
        db.session.add(reserva)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(error="Ese bloque ya esta reservado."), 409

        return jsonify(reserva.to_dict()), 201

    # ---- T9 · Listado (con filtro opcional por computadora) ----
    @app.get("/api/reservas")
    def listar_reservas():
        dia = v.fecha_valida(request.args.get("fecha"))
        desde, hasta = v.limites(dia)
        consulta = select(Reserva).where(Reserva.inicio >= desde, Reserva.inicio < hasta)

        recurso_id = request.args.get("recurso_id")
        if recurso_id:  # vacío = "Todos"
            consulta = consulta.where(Reserva.recurso_id == v.entero(recurso_id, "recurso_id"))

        filas = db.session.scalars(consulta.order_by(Reserva.inicio, Reserva.id)).all()
        return jsonify([r.to_dict() for r in filas])

    # ---- T9 · Cancelación ----
    @app.delete("/api/reservas/<int:reserva_id>")
    def cancelar_reserva(reserva_id):
        reserva = db.session.get(Reserva, reserva_id)
        if reserva is None:
            return jsonify(error="La reserva no existe. Actualiza la lista."), 404
        if reserva.inicio <= v.ahora():
            raise v.EntradaInvalida("Solo se cancelan reservas futuras.")
        db.session.delete(reserva)
        db.session.commit()
        return "", 204

    # T10
    @app.get("/api/resumen")
    def resumen():
        fecha = v.fecha_valida(request.args.get("fecha"))
        inicio_dia, fin_dia = v.limites(fecha)

        # contar cuantas reservas tiene cada recurso ese dia -- GROUP BY nos da
        # pares (recurso_id, cantidad) SOLO para los recursos que ya tienen alguna
        conteos = dict(db.session.execute(
            select(Reserva.recurso_id, func.count(Reserva.id))
            .where(Reserva.inicio >= inicio_dia, Reserva.inicio < fin_dia)
            .group_by(Reserva.recurso_id)
        ).all())

        # recorremos TODOS los recursos (no solo los que salieron en el conteo)
        # para que el resumen tambien muestre los que quedaron en 0 reservas ese dia
        filas = db.session.scalars(select(Recurso).order_by(Recurso.nombre)).all()
        por_recurso = [
            {"recurso": r.nombre, "reservas": conteos.get(r.id, 0)}
            for r in filas
        ]

        total = sum(conteos.values())
        capacidad = len(filas) * len(v.HORAS)

        return jsonify(
            fecha=fecha.isoformat(),
            total=total,
            capacidad=capacidad,
            porcentaje=round(total * 100 / capacidad, 1) if capacidad else 0,
            por_recurso=por_recurso,
        )

    return app
