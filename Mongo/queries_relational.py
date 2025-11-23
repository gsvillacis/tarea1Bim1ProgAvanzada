import sqlite3
from typing import List, Tuple, Optional
from db_relational import get_connection


def list_clinics() -> List[Tuple]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, address, phone, specialty FROM clinics")
    rows = cur.fetchall()
    conn.close()
    return rows


def list_doctors_by_clinic(clinic_id: int) -> List[Tuple]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, first_name, last_name, specialty, phone FROM doctors WHERE clinic_id = ?",
        (clinic_id,)
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def list_patients() -> List[Tuple]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, first_name, last_name, birthdate, phone, email FROM patients")
    rows = cur.fetchall()
    conn.close()
    return rows


def list_appointments_by_clinic(clinic_id: int) -> List[Tuple]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT a.id, a.date, a.reason, p.first_name || ' ' || p.last_name AS patient, d.first_name || ' ' || d.last_name AS doctor
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.clinic_id = ?
        ORDER BY a.date
        """,
        (clinic_id,)
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def add_clinic(name: str, address: str = None, phone: str = None, specialty: str = None) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO clinics (name, address, phone, specialty) VALUES (?, ?, ?, ?)",
        (name, address, phone, specialty)
    )
    conn.commit()
    clinic_id = cur.lastrowid
    conn.close()
    return clinic_id


def add_doctor(clinic_id: int, first_name: str, last_name: str, specialty: str = None, phone: str = None) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO doctors (clinic_id, first_name, last_name, specialty, phone) VALUES (?, ?, ?, ?, ?)",
        (clinic_id, first_name, last_name, specialty, phone)
    )
    conn.commit()
    doctor_id = cur.lastrowid
    conn.close()
    return doctor_id


def add_patient(first_name: str, last_name: str, birthdate: str = None, phone: str = None, email: str = None) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO patients (first_name, last_name, birthdate, phone, email) VALUES (?, ?, ?, ?, ?)",
        (first_name, last_name, birthdate, phone, email)
    )
    conn.commit()
    patient_id = cur.lastrowid
    conn.close()
    return patient_id


def schedule_appointment(clinic_id: int, doctor_id: int, patient_id: int, date: str, reason: str = None) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO appointments (clinic_id, doctor_id, patient_id, date, reason) VALUES (?, ?, ?, ?, ?)",
        (clinic_id, doctor_id, patient_id, date, reason)
    )
    conn.commit()
    appt_id = cur.lastrowid
    conn.close()
    return appt_id


def find_patient_by_name(name: str) -> List[Tuple]:
    conn = get_connection()
    cur = conn.cursor()
    like = f"%{name}%"
    cur.execute(
        "SELECT id, first_name, last_name, birthdate, phone, email FROM patients WHERE first_name LIKE ? OR last_name LIKE ?",
        (like, like)
    )
    rows = cur.fetchall()
    conn.close()
    return rows
