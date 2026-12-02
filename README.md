
# Tutoría360 | Sistema de gestión académica

Sistema web de gestión de tutorías académicas desarrollado
para la Universidad Politécnica de San Luis Potosí.

Proyecto final de la materia de Sistemas Virtuales — 2026.

## Características

- Dashboard con indicadores académicos.
- Registro y administración de alumnos.
- Administración de tutores.
- Programación de sesiones de tutoría.
- Seguimiento de observaciones y acuerdos.
- Exportación de reportes en formato CSV.
- Monitoreo de conectividad con la base de datos.
- Persistencia de información mediante Docker Volumes.

## Tecnologías utilizadas

- Python 3.12
- Flask
- Gunicorn
- MySQL 8.4
- HTML5
- CSS3
- JavaScript
- Docker
- Docker Compose
- Adminer

## Arquitectura

El sistema utiliza tres contenedores independientes:

| Servicio | Tecnología | Puerto |
| --- | --- | --- |
| Web | Flask + Gunicorn | 8080 |
| Database | MySQL | 3306 interno |
| Administration | Adminer | 8081 |

Los contenedores se comunican mediante una red privada
de Docker. La información se almacena en un volumen
persistente denominado mysql_data.

## Requisitos

- Docker Desktop o Docker Engine.
- Docker Compose.
- Navegador web.
- Git (opcional).

## Instalación y ejecución

1. Descargar o clonar el repositorio.
2. Abrir una terminal en la carpeta del proyecto.
3. Crear el archivo .env a partir de .env.example.
4. Configurar las contraseñas y la clave secreta.
5. Ejecutar:

```bash
docker compose up -d --build
```

6. Verificar los servicios:

```bash
docker compose ps
```

7. Acceder a la aplicación:

http://localhost:8080

## Administración de base de datos

Adminer está disponible en:

http://localhost:8081

Servidor: db

Las credenciales corresponden al archivo .env.

## Persistencia de datos

Para detener y eliminar los contenedores:

```bash
docker compose down
```

Para recrearlos:

```bash
docker compose up -d
```

Los registros se conservan en el volumen mysql_data.

ADVERTENCIA: No utilizar docker compose down -v
si se desea conservar la información.

## Estructura del proyecto

```text
Tutoria360/
├── app/
│   ├── app.py
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── templates/
│   └── static/
├── database/
│   └── init.sql
├── documentacion/
├── evidencias/
├── tests/
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Seguridad

- Consultas SQL parametrizadas.
- Variables de entorno para las credenciales.
- Aplicación ejecutada con un usuario sin privilegios root.
- Base de datos sin exposición directa al exterior.
- Validación de campos obligatorios.

Prototipo académico de ejecución local, sin autenticación
de usuarios. Utilizar únicamente datos ficticios.

## Capturas de pantalla

### Dashboard

![Dashboard](evidencias/10_dashboard.png)

### Registro de alumnos

![Alumnos](evidencias/11_registro_alumno.png)

## Institución

Universidad Politécnica de San Luis Potosí.

Materia: Sistemas Virtuales.

Proyecto académico — 2026.
