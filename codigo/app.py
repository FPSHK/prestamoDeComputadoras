from flask import Flask, jsonify, request
from flask_marshmallow import Marshmallow
from marshmallow import fields

app = Flask(__name__)
ma = Marshmallow(app)


# Esquema: dice que un libro necesita titulo y autor
class LibroSchema(ma.Schema):
    titulo = fields.Str(required=True)
    autor = fields.Str(required=True)


libro_schema = LibroSchema()

# Lista de libros (nuestra "base de datos" por ahora)
libros = [
    {"id": 1, "titulo": "Cien anos de soledad", "autor": "Gabriel Garcia Marquez"},
    {"id": 2, "titulo": "Don Quijote", "autor": "Miguel de Cervantes"},
]


# GET: devuelve todos los libros
@app.route("/books", methods=["GET"])
def get_books():
    return jsonify(libros)


# POST: agrega un libro nuevo
@app.route("/books", methods=["POST"])
def create_book():
    data = request.json

    # Marshmallow revisa que vengan titulo y autor
    errores = libro_schema.validate(data)
    if errores:
        return jsonify(errores), 400

    nuevo_libro = {
        "id": len(libros) + 1,
        "titulo": data["titulo"],
        "autor": data["autor"],
    }
    libros.append(nuevo_libro)
    return jsonify(nuevo_libro), 201


# PUT: cambia el titulo de un libro
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    data = request.json

    for libro in libros:
        if libro["id"] == book_id:
            libro["titulo"] = data["titulo"]
            return jsonify(libro)

    return jsonify({"error": "Libro no encontrado"}), 404


# DELETE: borra un libro
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    for libro in libros:
        if libro["id"] == book_id:
            libros.remove(libro)
            return jsonify({"mensaje": "Libro eliminado"})

    return jsonify({"error": "Libro no encontrado"}), 404


app.run(debug=True)
