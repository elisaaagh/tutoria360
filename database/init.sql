
-- =====================================================
-- TUTORIA360 - SISTEMA DE TUTORIAS UPSLP
-- Materia: Sistemas Virtuales
-- Motor de base de datos: MySQL
-- =====================================================

USE tutoria360;

SET NAMES utf8mb4;

ALTER DATABASE tutoria360
CHARACTER SET utf8mb4
COLLATE utf8mb4_0900_ai_ci;

-- 1. Catalogo de carreras
CREATE TABLE IF NOT EXISTS carreras (
    id_carrera INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL UNIQUE
);

-- 2. Catalogo de tutores
CREATE TABLE IF NOT EXISTS tutores (
    id_tutor INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    correo VARCHAR(150) NOT NULL UNIQUE,
    departamento VARCHAR(100),
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Registro de alumnos
CREATE TABLE IF NOT EXISTS alumnos (
    id_alumno INT AUTO_INCREMENT PRIMARY KEY,
    matricula VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(150) NOT NULL,
    correo VARCHAR(150) NOT NULL UNIQUE,
    id_carrera INT NOT NULL,
    semestre INT NOT NULL,
    id_tutor INT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_semestre
        CHECK (semestre BETWEEN 1 AND 12),

    CONSTRAINT fk_alumno_carrera
        FOREIGN KEY (id_carrera)
        REFERENCES carreras(id_carrera),

    CONSTRAINT fk_alumno_tutor
        FOREIGN KEY (id_tutor)
        REFERENCES tutores(id_tutor)
        ON DELETE SET NULL
);

-- 4. Registro de sesiones de tutoria
CREATE TABLE IF NOT EXISTS tutorias (
    id_tutoria INT AUTO_INCREMENT PRIMARY KEY,
    id_alumno INT NOT NULL,
    id_tutor INT NOT NULL,
    fecha_hora DATETIME NOT NULL,
    motivo VARCHAR(200) NOT NULL,
    observaciones TEXT,
    acuerdos TEXT,

    estado ENUM(
        'Programada',
        'Realizada',
        'Cancelada'
    ) NOT NULL DEFAULT 'Programada',

    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_tutoria_alumno
        FOREIGN KEY (id_alumno)
        REFERENCES alumnos(id_alumno),

    CONSTRAINT fk_tutoria_tutor
        FOREIGN KEY (id_tutor)
        REFERENCES tutores(id_tutor)
);

-- Datos iniciales de demostracion

INSERT IGNORE INTO carreras (nombre) VALUES
('Ingeniería en Tecnologías de la Información'),
('Ingeniería en Telemática'),
('Ingeniería en Sistemas y Tecnologías Industriales'),
('Ingeniería en Tecnologías de Manufactura'),
('Licenciatura en Administración y Gestión'),
('Licenciatura en Mercadotecnia Internacional');

INSERT IGNORE INTO tutores
    (nombre, correo, departamento)
VALUES
    ('Alejandro Martínez', 'alejandro@example.com', 'Tecnologías de la Información'),
    ('Laura Hernández', 'laura@example.com', 'Ciencias Básicas'),
    ('Daniel Rodríguez', 'daniel@example.com', 'Ingeniería');
