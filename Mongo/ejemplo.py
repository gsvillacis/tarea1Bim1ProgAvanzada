from pymongo import MongoClient
from bson import ObjectId
import re

def connect_to_mongo(uri: str = "mongodb://localhost:27017/", dbname: str = "clinicas"):
    client = MongoClient(uri)
    return client[dbname]


def mostrar_clinicas(db):
    docs = db.clinics.find()
    print("\nClínicas:")
    for d in docs:
        print(f"- [{d.get('_id')}] {d.get('name')} | Dirección: {d.get('address')} | Tel: {d.get('phone')} | Especialidad: {d.get('specialty')}")


def mostrar_doctores_por_clinica(db):
    cid = input("ID de la clínica o código (ej. CLI001): ")
    oid = resolve_clinic_identifier(db, cid)
    if oid is None:
        print("Clínica no encontrada.")
        return
    docs = db.doctors.find({"clinic_id": oid})
    print(f"\nDoctores en clínica {cid}:")
    for d in docs:
        id_display = d.get('_id')
        print(f"- [{id_display}] {d.get('first_name')} {d.get('last_name')} | {d.get('specialty')} | Tel: {d.get('phone')}")


def mostrar_pacientes(db):
    docs = db.patients.find()
    print("\nPacientes:")
    for p in docs:
        pid = p.get('_id')
        print(f"- [{pid}] {p.get('first_name')} {p.get('last_name')} | Nac: {p.get('birthdate')} | Tel: {p.get('phone')} | Email: {p.get('email')}")


def mostrar_citas_por_clinica(db):
    cid = input("ID de la clínica o código (ej. CLI001): ")
    oid = resolve_clinic_identifier(db, cid)
    if oid is None:
        print("Clínica no encontrada.")
        return
    appts = db.appointments.find({"clinic_id": oid}).sort("date", 1)
    print(f"\nCitas para clínica {cid}:")
    for a in appts:
        patient = db.patients.find_one({"_id": a.get('patient_id')})
        doctor = db.doctors.find_one({"_id": a.get('doctor_id')})
        # mostrar el identificador del doctor tal y como está almacenado
        if doctor is None:
            doctor_display = _id_str(a.get('doctor_id'))
            doctor_name = 'N/A'
        else:
            doctor_display = doctor.get('_id')
            doctor_name = f"{doctor.get('first_name')} {doctor.get('last_name')}"

        print(f"- [{a['_id']}] {a.get('date')} | Paciente: {patient.get('first_name')} {patient.get('last_name')} | Médico: {doctor_display} ({doctor_name}) | Motivo: {a.get('reason')}")


def agregar_clinica_interactiva(db):
    print("\nAgregar clínica:")
    name = input("Nombre: ")
    address = input("Dirección (opcional): ")
    phone = input("Teléfono (opcional): ")
    specialty = input("Especialidad principal (opcional): ")
    # Generar el siguiente código de clínica y usarlo como _id
    code = generate_next_clinic_code(db)
    db.clinics.insert_one({"_id": code, "name": name, "address": address or None, "phone": phone or None, "specialty": specialty or None})
    print(f"Clínica creada con _id {code}")


def agregar_doctor_interactivo(db):
    print("\nAgregar doctor:")
    clinic_id = input("ID de la clínica o código (ej. CLI001): ")
    cid = resolve_clinic_identifier(db, clinic_id)
    if cid is None:
        print("Clínica no encontrada.")
        return
    first = input("Nombre: ")
    last = input("Apellido: ")
    specialty = input("Especialidad (opcional): ")
    phone = input("Teléfono (opcional): ")
    code = generate_next_doctor_code(db)
    # usar code como _id
    db.doctors.insert_one({"_id": code, "clinic_id": cid, "first_name": first, "last_name": last, "specialty": specialty or None, "phone": phone or None})
    print(f"Doctor creado con _id {code}")


def agregar_paciente_interactivo(db):
    print("\nAgregar paciente:")
    first = input("Nombre: ")
    last = input("Apellido: ")
    birthdate = input("Fecha de nacimiento (YYYY-MM-DD) (opcional): ")
    phone = input("Teléfono (opcional): ")
    email = input("Email (opcional): ")
    code = generate_next_patient_code(db)
    db.patients.insert_one({"_id": code, "first_name": first, "last_name": last, "birthdate": birthdate or None, "phone": phone or None, "email": email or None})
    print(f"Paciente creado con _id {code}")


def agendar_cita_interactiva(db):
    print("\nAgendar cita:")
    clinic_id = input("ID de la clínica o código (ej. CLI001): ")
    doctor_id = input("ID del doctor o código (ej. DOC001): ")
    patient_id = input("ID del paciente: ")
    cid = resolve_clinic_identifier(db, clinic_id)
    did = resolve_doctor_identifier(db, doctor_id)
    pid = resolve_patient_identifier(db, patient_id)
    if cid is None:
        print("Clínica no encontrada.")
        return
    if did is None:
        print("Doctor no encontrado.")
        return
    if pid is None:
        print("Paciente no encontrado.")
        return
    date = input("Fecha y hora (YYYY-MM-DD HH:MM): ")
    reason = input("Motivo (opcional): ")
    code = generate_next_appointment_code(db)
    doc = {"_id": code, "clinic_id": cid, "doctor_id": did, "patient_id": pid, "date": date, "reason": reason or None}
    try:
        db.appointments.insert_one(doc)
    except Exception as e:
        print(f"Error al crear la cita: {e}")
        return

    # Recuperar el documento insertado y mostrar su _id para asegurarnos del formato
    inserted = db.appointments.find_one({"_id": code})
    if inserted:
        print(f"Cita agendada con ID {inserted.get('_id')}")
    else:
        print("Cita creada, pero no fue posible verificar el _id tras la inserción.")


def buscar_paciente_interactivo(db):
    name = input("Nombre o apellido a buscar: ")
    regex = {"$regex": name, "$options": "i"}
    results = db.patients.find({"$or": [{"first_name": regex}, {"last_name": regex}]})
    found = False
    for r in results:
        found = True
        print(f"- [{r['_id']}] {r.get('first_name')} {r.get('last_name')} | Nac: {r.get('birthdate')} | Tel: {r.get('phone')} | Email: {r.get('email')}")
    if not found:
        print("No se encontraron pacientes.")


def generate_next_clinic_code(db):
    # Busca los identificadores existentes que ya tengan formato CLI### y calcula el siguiente
    pattern = re.compile(r"^CLI(\d{3})$")
    max_num = 0
    # Revisar únicamente `_id` (string) con formato CLI###
    for c in db.clinics.find({}, {"_id": 1}):
        _id = c.get('_id')
        if isinstance(_id, str):
            m = pattern.match(_id)
            if m:
                try:
                    n = int(m.group(1))
                    if n > max_num:
                        max_num = n
                except ValueError:
                    pass
    next_num = max_num + 1
    return f"CLI{next_num:03d}"


def resolve_clinic_identifier(db, identifier: str):
    # Permite identificar clínica por código (CLI001) o por ObjectId (hex)
    identifier = identifier.strip()
    # Si el usuario ingresa el formato CLI### (ahora usamos ese valor como _id), lo devolvemos si existe
    if re.match(r"^CLI\d{3}$", identifier, re.IGNORECASE):
        candidate = identifier.upper()
        doc = db.clinics.find_one({"_id": candidate})
        return candidate if doc else None
    # intentar convertir a ObjectId (para compatibilidad antigua)
    try:
        oid = ObjectId(identifier)
        # si hay una clínica con ese _id, devolverlo
        doc = db.clinics.find_one({"_id": oid})
        return oid if doc else None
    except Exception:
        return None



def _id_str(oid):
    try:
        return str(oid)
    except Exception:
        return "<unknown>"


def generate_next_doctor_code(db):
    # Busca los códigos existentes con el patrón DOC### en `_id` y calcula el siguiente
    pattern = re.compile(r"^DOC(\d{3})$")
    max_num = 0
    for c in db.doctors.find({}, {"_id": 1}):
        _id = c.get('_id')
        if isinstance(_id, str):
            m = pattern.match(_id)
            if m:
                try:
                    n = int(m.group(1))
                    if n > max_num:
                        max_num = n
                except ValueError:
                    pass
    next_num = max_num + 1
    return f"DOC{next_num:03d}"


def generate_next_patient_code(db):
    # Busca los identificadores existentes que ya tengan formato PAC### y calcula el siguiente
    pattern = re.compile(r"^PAC(\d{3})$")
    max_num = 0
    for c in db.patients.find({}, {"_id": 1}):
        _id = c.get('_id')
        if isinstance(_id, str):
            m = pattern.match(_id)
            if m:
                try:
                    n = int(m.group(1))
                    if n > max_num:
                        max_num = n
                except ValueError:
                    pass
    next_num = max_num + 1
    return f"PAC{next_num:03d}"


def generate_next_appointment_code(db):
    # Busca los identificadores existentes que ya tengan formato CITA### y calcula el siguiente
    pattern = re.compile(r"^CITA(\d{3})$")
    max_num = 0
    for c in db.appointments.find({}, {"_id": 1}):
        _id = c.get('_id')
        if isinstance(_id, str):
            m = pattern.match(_id)
            if m:
                try:
                    n = int(m.group(1))
                    if n > max_num:
                        max_num = n
                except ValueError:
                    pass
    next_num = max_num + 1
    return f"CITA{next_num:03d}"


def resolve_doctor_identifier(db, identifier: str):
    identifier = identifier.strip()
    # Si el identificador tiene formato DOC###, probar como _id primero (ahora usamos _id = DOC### para doctores)
    if re.match(r"^DOC\d{3}$", identifier, re.IGNORECASE):
        candidate = identifier.upper()
        doc = db.doctors.find_one({"_id": candidate})
        return candidate if doc else None
    try:
        return ObjectId(identifier)
    except Exception:
        return None


def resolve_patient_identifier(db, identifier: str):
    identifier = identifier.strip()
    if re.match(r"^PAC\d{3}$", identifier, re.IGNORECASE):
        candidate = identifier.upper()
        doc = db.patients.find_one({"_id": candidate})
        return candidate if doc else None
    try:
        return ObjectId(identifier)
    except Exception:
        return None


def main():
    db = connect_to_mongo()
    print("Conectado a MongoDB y base 'clinicas'.")

    while True:
        print("\n--- Menú Clínicas (MongoDB) ---")
        print("1. Agregar Clinica")
        print("2. Agregar doctor")
        print("3. Agregar paciente")
        print("4. Mostrar Clinicas")
        print("5. Mostrar doctores por clinica")
        print("6. Mostrar pacientes")
        print("7. Agendar Citas")
        print("8. Mostrar citas por clinica")
        print("9. Buscar Paciente por Nombre")
        print("10. Salir")
        opt = input("Seleccione opción (1-10): ")

        if opt == "1":
            agregar_clinica_interactiva(db)
        
        elif opt == "2":
            agregar_doctor_interactivo(db)
        elif opt == "3":
            agregar_paciente_interactivo(db)
        elif opt == "4":
            mostrar_clinicas(db)
        elif opt == "5":
            mostrar_doctores_por_clinica(db)
        elif opt == "6":
            mostrar_pacientes(db)
        elif opt == "7":
            agendar_cita_interactiva(db)
        elif opt == "8":
            mostrar_citas_por_clinica(db)
        elif opt == "9":
            buscar_paciente_interactivo(db)
        elif opt == "10":
            print("Saliendo.")
            break
        else:
            print("Opción inválida. Por favor selecciona un número entre 1 y 10.")


if __name__ == "__main__":
    main()
