
import os
import csv
import io

from flask import (
    Flask, jsonify, request,
    render_template, Response
)
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.json.ensure_ascii = False

# =============================================
# CONEXION A BASE DE DATOS
# =============================================

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"],
        charset="utf8mb4",
        collation="utf8mb4_0900_ai_ci",
        use_unicode=True,
        connection_timeout=5
    )


def query(sql, params=(), write=False):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(sql, params)

        if write:
            connection.commit()
            return cursor.lastrowid

        return cursor.fetchall()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# =============================================
# MANEJO DE ERRORES
# =============================================

@app.errorhandler(Error)
def database_error(error):
    app.logger.error("Database error: %s", error)

    if error.errno == 1062:
        return jsonify({
            "error": "Ya existe un registro con esos datos."
        }), 409

    if error.errno in (1451, 1452):
        return jsonify({
            "error": "El registro tiene relaciones con otros datos."
        }), 409

    return jsonify({
        "error": "Error en la base de datos."
    }), 500


@app.errorhandler(ValueError)
def validation_error(error):
    return jsonify({"error": str(error)}), 400


def required(data, fields):
    for field in fields:
        value = data.get(field)

        if value is None or str(value).strip() == "":
            raise ValueError(f"Campo obligatorio: {field}")


def get_data():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("Datos JSON invalidos.")

    return data


# =============================================
# PAGINA PRINCIPAL
# =============================================

@app.get("/")
def index():
    return render_template("index.html")


# =============================================
# ESTADO DEL SISTEMA
# =============================================

@app.get("/api/health")
def health():
    try:
        query("SELECT 1")

        return jsonify({
            "web": "Activo",
            "database": "Conectada",
            "status": "healthy"
        })

    except Error:
        return jsonify({
            "web": "Activo",
            "database": "Desconectada",
            "status": "unhealthy"
        }), 503


# =============================================
# DASHBOARD
# =============================================

@app.get("/api/dashboard")
def dashboard():
    stats = query("""
        SELECT
            (SELECT COUNT(*) FROM alumnos)
                AS alumnos,
            (SELECT COUNT(*) FROM tutores
             WHERE activo = TRUE)
                AS tutores,
            (SELECT COUNT(*) FROM tutorias
             WHERE estado = 'Programada')
                AS pendientes,
            (SELECT COUNT(*) FROM tutorias
             WHERE estado = 'Realizada')
                AS realizadas,
            (SELECT COUNT(*) FROM tutorias
             WHERE estado = 'Cancelada')
                AS canceladas
    """)[0]

    monthly = query("""
        SELECT
            DATE_FORMAT(fecha_hora, '%Y-%m') AS mes,
            COUNT(*) AS total
        FROM tutorias
        GROUP BY mes
        ORDER BY mes DESC
        LIMIT 12
    """)

    return jsonify({
        "indicadores": stats,
        "actividad_mensual": monthly[::-1]
    })


# =============================================
# CATALOGO DE CARRERAS
# =============================================

@app.get("/api/carreras")
def carreras():
    return jsonify(query("""
        SELECT * FROM carreras
        ORDER BY nombre
    """))


# =============================================
# MODULO DE ALUMNOS
# =============================================

@app.get("/api/alumnos")
def alumnos():
    search = "%" + request.args.get("q", "") + "%"

    rows = query("""
        SELECT
            a.*,
            c.nombre AS carrera,
            t.nombre AS tutor
        FROM alumnos a
        INNER JOIN carreras c
            ON a.id_carrera = c.id_carrera
        LEFT JOIN tutores t
            ON a.id_tutor = t.id_tutor
        WHERE a.nombre LIKE %s
           OR a.matricula LIKE %s
           OR a.correo LIKE %s
        ORDER BY a.id_alumno DESC
    """, (search, search, search))

    return jsonify(rows)


def alumno_values(data):
    required(data, [
        "matricula", "nombre", "correo",
        "id_carrera", "semestre"
    ])

    semestre = int(data["semestre"])

    if not 1 <= semestre <= 12:
        raise ValueError("Semestre fuera de rango.")

    correo = str(data["correo"]).strip()

    if "@" not in correo:
        raise ValueError("Correo electronico invalido.")

    return (
        str(data["matricula"]).strip(),
        str(data["nombre"]).strip(),
        correo,
        int(data["id_carrera"]),
        semestre,
        int(data["id_tutor"]) if data.get("id_tutor") else None
    )


@app.post("/api/alumnos")
def crear_alumno():
    values = alumno_values(get_data())

    new_id = query("""
        INSERT INTO alumnos (
            matricula, nombre, correo,
            id_carrera, semestre, id_tutor
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """, values, write=True)

    return jsonify({
        "message": "Alumno registrado correctamente.",
        "id": new_id
    }), 201


@app.put("/api/alumnos/<int:alumno_id>")
def editar_alumno(alumno_id):
    values = alumno_values(get_data())

    query("""
        UPDATE alumnos
        SET matricula = %s,
            nombre = %s,
            correo = %s,
            id_carrera = %s,
            semestre = %s,
            id_tutor = %s
        WHERE id_alumno = %s
    """, values + (alumno_id,), write=True)

    return jsonify({
        "message": "Alumno actualizado correctamente."
    })


@app.delete("/api/alumnos/<int:alumno_id>")
def eliminar_alumno(alumno_id):
    query("""
        DELETE FROM alumnos
        WHERE id_alumno = %s
    """, (alumno_id,), write=True)

    return jsonify({
        "message": "Alumno eliminado correctamente."
    })


# =============================================
# MODULO DE TUTORES
# =============================================

@app.get("/api/tutores")
def tutores():
    return jsonify(query("""
        SELECT * FROM tutores
        ORDER BY nombre
    """))


@app.post("/api/tutores")
def crear_tutor():
    data = get_data()

    required(data, ["nombre", "correo"])

    new_id = query("""
        INSERT INTO tutores (
            nombre, correo, departamento
        )
        VALUES (%s, %s, %s)
    """, (
        data["nombre"],
        data["correo"],
        data.get("departamento", "")
    ), write=True)

    return jsonify({
        "message": "Tutor registrado correctamente.",
        "id": new_id
    }), 201


@app.put("/api/tutores/<int:tutor_id>")
def editar_tutor(tutor_id):
    data = get_data()

    required(data, ["nombre", "correo"])

    query("""
        UPDATE tutores
        SET nombre = %s,
            correo = %s,
            departamento = %s,
            activo = %s
        WHERE id_tutor = %s
    """, (
        data["nombre"],
        data["correo"],
        data.get("departamento", ""),
        bool(data.get("activo", True)),
        tutor_id
    ), write=True)

    return jsonify({
        "message": "Tutor actualizado correctamente."
    })


# =============================================
# MODULO DE TUTORIAS
# =============================================

@app.get("/api/tutorias")
def tutorias():
    return jsonify(query("""
        SELECT
            s.*,
            a.nombre AS alumno,
            a.matricula,
            t.nombre AS tutor,
            DATE_FORMAT(
                s.fecha_hora, '%Y-%m-%dT%H:%i'
            ) AS fecha_formulario
        FROM tutorias s
        INNER JOIN alumnos a
            ON s.id_alumno = a.id_alumno
        INNER JOIN tutores t
            ON s.id_tutor = t.id_tutor
        ORDER BY s.fecha_hora DESC
    """))


@app.post("/api/tutorias")
def crear_tutoria():
    data = get_data()

    required(data, [
        "id_alumno", "id_tutor",
        "fecha_hora", "motivo"
    ])

    new_id = query("""
        INSERT INTO tutorias (
            id_alumno, id_tutor,
            fecha_hora, motivo
        )
        VALUES (%s, %s, %s, %s)
    """, (
        data["id_alumno"],
        data["id_tutor"],
        data["fecha_hora"],
        data["motivo"]
    ), write=True)

    return jsonify({
        "message": "Tutoria programada correctamente.",
        "id": new_id
    }), 201


@app.put("/api/tutorias/<int:tutoria_id>")
def actualizar_tutoria(tutoria_id):
    data = get_data()

    estado = data.get("estado", "Programada")

    if estado not in [
        "Programada", "Realizada", "Cancelada"
    ]:
        raise ValueError("Estado invalido.")

    query("""
        UPDATE tutorias
        SET estado = %s,
            observaciones = %s,
            acuerdos = %s
        WHERE id_tutoria = %s
    """, (
        estado,
        data.get("observaciones", ""),
        data.get("acuerdos", ""),
        tutoria_id
    ), write=True)

    return jsonify({
        "message": "Tutoria actualizada correctamente."
    })


# =============================================
# EXPORTACION DE REPORTES
# =============================================

@app.get("/api/reportes/alumnos")
def reporte_alumnos():
    rows = query("""
        SELECT
            a.matricula,
            a.nombre,
            a.correo,
            c.nombre AS carrera,
            a.semestre,
            COALESCE(t.nombre, 'Sin asignar') AS tutor
        FROM alumnos a
        INNER JOIN carreras c
            ON a.id_carrera = c.id_carrera
        LEFT JOIN tutores t
            ON a.id_tutor = t.id_tutor
        ORDER BY a.nombre
    """)

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Matricula", "Nombre", "Correo",
        "Carrera", "Semestre", "Tutor"
    ])

    for row in rows:
        values = []

        for value in row.values():
            text = str(value) if value is not None else ""

            if text.lstrip().startswith(("=", "+", "-", "@")):
                text = "'" + text

            values.append(text)

        writer.writerow(values)

    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=alumnos.csv"
        }
    )


# =============================================
# EJECUCION LOCAL
# =============================================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
