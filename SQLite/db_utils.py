import sqlite3
import os
from typing import List, Tuple, Optional

# Use the database file in the same folder as these scripts
DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    """Crea las tablas si no existen."""
    with get_connection() as con:
        cur = con.cursor()

        # Si las tablas existen con el id como INTEGER (esquema antiguo), recrearlas
        def needs_recreate(table_name: str) -> bool:
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
            if not cur.fetchone():
                return False
            cur.execute(f"PRAGMA table_info({table_name})")
            cols = cur.fetchall()
            for col in cols:
                # col: (cid, name, type, notnull, dflt_value, pk)
                if col[1] == 'id' and (not col[2] or col[2].upper() != 'TEXT'):
                    return True
            return False

        if any(needs_recreate(t) for t in ('clinicas', 'doctores', 'pacientes', 'citas')):
            cur.executescript('''
            DROP TABLE IF EXISTS citas;
            DROP TABLE IF EXISTS doctores;
            DROP TABLE IF EXISTS pacientes;
            DROP TABLE IF EXISTS clinicas;
            ''')

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS clinicas (
                id TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                direccion TEXT,
                telefono TEXT
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS doctores (
                id TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                especialidad TEXT,
                clinica_id TEXT,
                FOREIGN KEY(clinica_id) REFERENCES clinicas(id)
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS pacientes (
                id TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                edad INTEGER,
                telefono TEXT
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS citas (
                id TEXT PRIMARY KEY,
                paciente_id TEXT NOT NULL,
                doctor_id TEXT NOT NULL,
                fecha TEXT NOT NULL,
                hora TEXT,
                motivo TEXT,
                FOREIGN KEY(paciente_id) REFERENCES pacientes(id),
                FOREIGN KEY(doctor_id) REFERENCES doctores(id)
            );
            """
        )
        con.commit()


def add_clinica(nombre: str, direccion: str = None, telefono: str = None) -> str:
    cid = _generate_id('clinicas', 'CLI', 3)
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO clinicas (id, nombre, direccion, telefono) VALUES (?, ?, ?, ?)",
            (cid, nombre, direccion, telefono),
        )
        con.commit()
        return cid


def add_doctor(nombre: str, especialidad: str, clinica_id: str) -> str:
    did = _generate_id('doctores', 'DOC', 3)
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO doctores (id, nombre, especialidad, clinica_id) VALUES (?, ?, ?, ?)",
            (did, nombre, especialidad, clinica_id),
        )
        con.commit()
        return did


def add_paciente(nombre: str, edad: Optional[int] = None, telefono: str = None) -> str:
    pid = _generate_id('pacientes', 'PAC', 3)
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO pacientes (id, nombre, edad, telefono) VALUES (?, ?, ?, ?)",
            (pid, nombre, edad, telefono),
        )
        con.commit()
        return pid


def get_clinicas() -> List[Tuple]:
    with get_connection() as con:
        cur = con.cursor()
        cur.execute("SELECT id, nombre, direccion, telefono FROM clinicas")
        return cur.fetchall()


def _generate_id(table: str, prefix: str, width: int = 3) -> str:
    """Genera el próximo ID con prefijo. Ej: prefix='CLI' -> CLI001"""
    allowed = {"clinicas", "doctores", "pacientes", "citas"}
    if table not in allowed:
        raise ValueError("Tabla no permitida para generación de ID")
    with get_connection() as con:
        cur = con.cursor()
        pos = len(prefix) + 1
        # Obtener el máximo valor numérico ya usado
        sql = f"SELECT MAX(CAST(SUBSTR(id, {pos}) AS INTEGER)) FROM {table} WHERE id LIKE ?"
        cur.execute(sql, (prefix + '%',))
        row = cur.fetchone()
        max_val = row[0] if row is not None else None
        next_num = (max_val or 0) + 1
        return f"{prefix}{str(next_num).zfill(width)}"



def get_doctores_por_clinica(clinica_id: str) -> List[Tuple]:
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "SELECT id, nombre, especialidad FROM doctores WHERE clinica_id = ?",
            (clinica_id,),
        )
        return cur.fetchall()


def get_pacientes() -> List[Tuple]:
    with get_connection() as con:
        cur = con.cursor()
        cur.execute("SELECT id, nombre, edad, telefono FROM pacientes")
        return cur.fetchall()


def agendar_cita(paciente_id: str, doctor_id: str, fecha: str, hora: str = None, motivo: str = None) -> str:
    cita_id = _generate_id('citas', 'CITA', 3)
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO citas (id, paciente_id, doctor_id, fecha, hora, motivo) VALUES (?, ?, ?, ?, ?, ?)",
            (cita_id, paciente_id, doctor_id, fecha, hora, motivo),
        )
        con.commit()
        return cita_id


def get_citas_por_clinica(clinica_id: str) -> List[Tuple]:
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT c.id, p.nombre as paciente, d.nombre as doctor, d.especialidad, c.fecha, c.hora, c.motivo
            FROM citas c
            JOIN pacientes p ON c.paciente_id = p.id
            JOIN doctores d ON c.doctor_id = d.id
            WHERE d.clinica_id = ?
            ORDER BY c.fecha, c.hora
            """,
            (clinica_id,),
        )
        return cur.fetchall()


def buscar_paciente_por_nombre(nombre: str) -> List[Tuple]:
    with get_connection() as con:
        cur = con.cursor()
        like_pattern = f"%{nombre}%"
        cur.execute(
            "SELECT id, nombre, edad, telefono FROM pacientes WHERE nombre LIKE ?",
            (like_pattern,),
        )
        return cur.fetchall()
