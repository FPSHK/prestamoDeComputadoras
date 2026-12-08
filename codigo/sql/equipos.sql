-- Active: 1795798776732@@127.0.0.1@3306@mysql
CREATE DATABASE IF NOT EXISTS fullstack_equipos
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE fullstack_equipos;

CREATE TABLE personas (
    id  INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    email VARCHAR (120) NOT NULL,
    CONSTRAINT uq_personas_email UNIQUE (email)
) ENGINE=InnoDB;

CREATE TABLE recursos (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    categoria VARCHAR(60) NOT NULL,
    CONSTRAINT uq_recursos_nombre UNIQUE (nombre)
)ENGINE=InnoDB;

CREATE TABLE reservas (
    id  INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    persona_id INT NOT NULL,
    recurso_id INT NOT NULL,
    inicio DATETIME NOT NULL,
    motivo VARCHAR(200) NOT NULL,
    CONSTRAINT fk_reservas_persona
        FOREIGN KEY (persona_id) REFERENCES personas(id),
    CONSTRAINT fk_reservas_recurso
        FOREIGN KEY (recurso_id) REFERENCES recursos(id),
    CONSTRAINT uq_recurso_inicio UNIQUE (recurso_id, inicio),
    CONSTRAINT uq_persona_inicio UNIQUE (persona_id, inicio)    
) ENGINE=InnoDB;

SHOW TABLES;
DESCRIBE reservas;

INSERT INTO personas (nombre, email) VALUES
    ('Jadriel Centeno', 'jadriel@ejemplo.com'),
    ('Janiel Valentin', 'janiel@ejemplo.com');

INSERT INTO recursos (nombre, categoria) VALUES
    ('Laptop EQ001', 'Windows'),
    ('Laptop EQ002', 'Linux'),
    ('Laptop EQ003', 'Linux'),
    ('Laptop EQ004', 'MacOS');