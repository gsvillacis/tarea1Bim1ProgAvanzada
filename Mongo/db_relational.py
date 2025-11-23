import sqlite3
from sqlite3 import Connection
from typing import List, Tuple

DB_PATH = "clinicas.db"


def get_connection() -> Connection:
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS clinics (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT,
            phone TEXT,
            specialty TEXT
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY,
            clinic_id INTEGER NOT NULL,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            specialty TEXT,
            phone TEXT,
            FOREIGN KEY (clinic_id) REFERENCES clinics(id)
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            birthdate TEXT,
            phone TEXT,
            email TEXT
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY,
            clinic_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            patient_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            reason TEXT,
            FOREIGN KEY (clinic_id) REFERENCES clinics(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id),
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        );
        """
    )

    conn.commit()
    conn.close()


def insert_sample_data():
    conn = get_connection()
    cur = conn.cursor()

    # Insert clinics
    clinics = [
        ("Clínica San José", "Av. Principal 123", "0991234567", "General"),
        ("Centro Médico Las Flores", "Calle 45 10-22", "0987654321", "Pediatría"),
        ("Clínica Salud Total", "Boulevard 5", "097000111", "Cardiología")
    ]
    cur.executemany(
        "INSERT INTO clinics (name, address, phone, specialty) VALUES (?, ?, ?, ?)", clinics
    )

    # Insert doctors
    doctors = [
        (1, "Carlos", "Paz", "General", "0991112222"),
        (1, "Ana", "Lopez", "Medicina Interna", "0993334444"),
        (2, "María", "Cruz", "Pediatría", "0984445555"),
        (3, "José", "Ramírez", "Cardiología", "0972223333")
    ]
    cur.executemany(
        "INSERT INTO doctors (clinic_id, first_name, last_name, specialty, phone) VALUES (?, ?, ?, ?, ?)", doctors
    )

    # Insert patients
    patients = [
        ("Luis", "García", "1985-06-12", "0995556666", "luis@example.com"),
        ("Sofía", "Méndez", "1990-09-02", "0982223333", "sofia@example.com"),
        ("Miguel", "Álvarez", "2000-01-20", "0974445555", "miguel@example.com")
    ]
    cur.executemany(
        "INSERT INTO patients (first_name, last_name, birthdate, phone, email) VALUES (?, ?, ?, ?, ?)", patients
    )

    # Insert appointments
    appointments = [
        (1, 1, 1, "2025-12-01 09:00", "Consulta general"),
        (1, 2, 2, "2025-12-02 10:30", "Control de presión"),
        (2, 3, 3, "2025-12-03 11:00", "Vacunación")
    ]
    cur.executemany(
        "INSERT INTO appointments (clinic_id, doctor_id, patient_id, date, reason) VALUES (?, ?, ?, ?, ?)", appointments
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    insert_sample_data()
    print("Base de datos relacional 'clinicas.db' creada con datos de ejemplo.")
