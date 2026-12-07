"""Pruebas de las rutas de Janiel (T5 y T9). SQLite en memoria; el reloj se fija."""
import sys
from datetime import datetime
from pathlib import Path

import pytest
from sqlalchemy import event

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import validaciones
from models import Persona, Recurso, Reserva, db

AHORA = datetime(2030, 4, 1, 10, 30)  # lunes 10:30


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(validaciones, "ahora", lambda: AHORA)
    import app as modulo
    aplicacion = modulo.create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    with aplicacion.app_context():
        @event.listens_for(db.engine, "connect")
        def fk(conexion, _):
            conexion.execute("PRAGMA foreign_keys=ON")
        db.create_all()
        db.session.add_all([
            Persona(nombre="Uno", email="uno@example.org"), Persona(nombre="Dos", email="dos@example.org"),
            Recurso(nombre="Laptop EQ001", categoria="Windows"), Recurso(nombre="Laptop EQ002", categoria="Linux")])
        db.session.commit()
    with aplicacion.test_client() as c:
        c.app = aplicacion
        yield c
    with aplicacion.app_context():
        db.drop_all()


def reservar(client, persona, recurso, hora, dia=(2030, 4, 2)):
    with client.app.app_context():
        r = Reserva(persona_id=persona, recurso_id=recurso, inicio=datetime(*dia, hora), motivo="práctica")
        db.session.add(r)
        db.session.commit()
        return r.id


# ---- T5 disponibilidad ----
def test_disponibilidad_marca_ocupado_y_libre(client):
    reservar(client, 1, 1, 9)
    datos = client.get("/api/disponibilidad?fecha=2030-04-02&recurso_id=1").get_json()
    assert len(datos) == 9
    por_hora = {b["hora"]: b["estado"] for b in datos}
    assert por_hora["09:00"] == "Ocupado" and por_hora["10:00"] == "Disponible"


def test_disponibilidad_hoy_marca_horas_pasadas(client):
    datos = client.get("/api/disponibilidad?fecha=2030-04-01&recurso_id=1").get_json()
    por_hora = {b["hora"]: b["estado"] for b in datos}
    assert por_hora["10:00"] == "Pasó" and por_hora["11:00"] == "Disponible"


def test_disponibilidad_recurso_inexistente_404(client):
    assert client.get("/api/disponibilidad?fecha=2030-04-02&recurso_id=99").status_code == 404


@pytest.mark.parametrize("consulta", ["fecha=2030-03-31&recurso_id=1", "fecha=2030-05-02&recurso_id=1",
                                      "fecha=abc&recurso_id=1", "fecha=2030-04-02&recurso_id=true",
                                      "fecha=2030-04-02"])
def test_disponibilidad_entrada_invalida_400(client, consulta):
    assert client.get(f"/api/disponibilidad?{consulta}").status_code == 400


# ---- T9 listado y filtro ----
def test_listar_todos_y_filtrar_por_computadora(client):
    reservar(client, 1, 1, 9)
    reservar(client, 2, 2, 11)
    todos = client.get("/api/reservas?fecha=2030-04-02").get_json()
    assert [r["recurso"] for r in todos] == ["Laptop EQ001", "Laptop EQ002"]
    solo2 = client.get("/api/reservas?fecha=2030-04-02&recurso_id=2").get_json()
    assert [r["recurso"] for r in solo2] == ["Laptop EQ002"]
    vacio = client.get("/api/reservas?fecha=2030-04-02&recurso_id=").get_json()  # "Todos"
    assert len(vacio) == 2


def test_listar_solo_el_dia_pedido(client):
    reservar(client, 1, 1, 9, dia=(2030, 4, 2))
    reservar(client, 2, 1, 9, dia=(2030, 4, 3))
    assert len(client.get("/api/reservas?fecha=2030-04-03").get_json()) == 1


def test_listar_recurso_invalido_400(client):
    assert client.get("/api/reservas?fecha=2030-04-02&recurso_id=1.5").status_code == 400


# ---- T9 cancelación ----
def test_cancelar_futura_204_y_libera_bloque(client):
    rid = reservar(client, 1, 1, 9)
    assert client.delete(f"/api/reservas/{rid}").status_code == 204
    assert client.get("/api/reservas?fecha=2030-04-02").get_json() == []
    estados = {b["hora"]: b["estado"] for b in client.get("/api/disponibilidad?fecha=2030-04-02&recurso_id=1").get_json()}
    assert estados["09:00"] == "Disponible"


def test_cancelar_inexistente_404(client):
    assert client.delete("/api/reservas/999").status_code == 404


def test_cancelar_reserva_pasada_400(client):
    rid = reservar(client, 1, 1, 8, dia=(2030, 4, 1))  # 08:00 de hoy, ya comenzó
    assert client.delete(f"/api/reservas/{rid}").status_code == 400


def test_pagina_principal_incluye_filtro(client):
    html = client.get("/").get_data(as_text=True)
    assert 'id="filtro-recurso"' in html and "Filtrar por computadora" in html


# ---- T3 recursos ----
def test_listar_recursos_ordenados_con_tipo(client):
    datos = client.get("/api/recursos").get_json()
    assert [r["nombre"] for r in datos] == ["Laptop EQ001", "Laptop EQ002"]
    assert datos[0]["categoria"] == "Windows" and set(datos[0]) == {"id", "nombre", "categoria"}
