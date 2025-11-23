from db_utils import (
    init_db,
    add_clinica,
    add_doctor,
    add_paciente,
    get_clinicas,
    get_doctores_por_clinica,
    get_pacientes,
    agendar_cita,
    get_citas_por_clinica,
    buscar_paciente_por_nombre,
)


def pausa():
    input("Presione Enter para continuar...")


def mostrar_clinicas():
    clinicas = get_clinicas()
    if not clinicas:
        print("No hay clínicas registradas.")
        return
    for c in clinicas:
        print(f"ID: {c[0]} | Nombre: {c[1]} | Dirección: {c[2]} | Tel: {c[3]}")


def mostrar_doctores_por_clinica():
    mostrar_clinicas()
    cid = input("Ingrese ID de la clínica: ").strip()
    if not cid:
        print("ID inválido")
        return
    docs = get_doctores_por_clinica(cid)
    if not docs:
        print("No hay doctores para esa clínica.")
        return
    for d in docs:
        print(f"ID: {d[0]} | Nombre: {d[1]} | Especialidad: {d[2]}")


def mostrar_pacientes():
    pacientes = get_pacientes()
    if not pacientes:
        print("No hay pacientes registrados.")
        return
    for p in pacientes:
        print(f"ID: {p[0]} | Nombre: {p[1]} | Edad: {p[2]} | Tel: {p[3]}")


def mostrar_citas_por_clinica():
    mostrar_clinicas()
    cid = input("Ingrese ID de la clínica para ver sus citas: ").strip()
    if not cid:
        print("ID inválido")
        return
    citas = get_citas_por_clinica(cid)
    if not citas:
        print("No hay citas para esa clínica.")
        return
    for c in citas:
        print(f"ID cita: {c[0]} | Paciente: {c[1]} | Doctor: {c[2]} ({c[3]}) | Fecha: {c[4]} Hora: {c[5]} | Motivo: {c[6]}")


def buscar_paciente():
    nombre = input("Ingrese nombre (o parte) a buscar: ")
    if not nombre.strip():
        print("Entrada vacía.")
        return
    res = buscar_paciente_por_nombre(nombre)
    if not res:
        print("No se encontraron pacientes.")
        return
    for r in res:
        print(f"ID: {r[0]} | Nombre: {r[1]} | Edad: {r[2]} | Tel: {r[3]}")


def menu():
    init_db()
    while True:
        print('\n--- Menú Clínicas (SQLite) ---')
        print('1. Agregar Clinica')
        print('2. Agregar doctor')
        print('3. Agregar paciente')
        print('4. Mostrar Clinicas')
        print('5. Mostrar doctores por clinica')
        print('6. Mostrar pacientes')
        print('7. Agendar Citas')
        print('8. Mostrar citas por clinica')
        print('9. Buscar Paciente por Nombre')
        print('10. Salir')
        opcion = input('Seleccione opción (1-10): ')

        if opcion == '1':
            nombre = input('Nombre clínica: ')
            direccion = input('Dirección (opcional): ')
            telefono = input('Teléfono (opcional): ')
            cid = add_clinica(nombre, direccion or None, telefono or None)
            print(f'Clínica creada con ID {cid}')
            pausa()
        elif opcion == '2':
            mostrar_clinicas()
            clinica_id = input('ID de clínica para el doctor: ').strip()
            if not clinica_id:
                print('ID inválido')
                pausa()
                continue
            nombre = input('Nombre doctor: ')
            especialidad = input('Especialidad: ')
            did = add_doctor(nombre, especialidad or None, clinica_id)
            print(f'Doctor creado con ID {did}')
            pausa()
        elif opcion == '3':
            nombre = input('Nombre paciente: ')
            try:
                edad = input('Edad (opcional): ')
                edad_val = int(edad) if edad.strip() else None
            except ValueError:
                edad_val = None
            telefono = input('Teléfono (opcional): ')
            pid = add_paciente(nombre, edad_val, telefono or None)
            print(f'Paciente creado con ID {pid}')
            pausa()
        elif opcion == '4':
            mostrar_clinicas()
            pausa()
        elif opcion == '5':
            mostrar_doctores_por_clinica()
            pausa()
        elif opcion == '6':
            mostrar_pacientes()
            pausa()
        elif opcion == '7':
            # Agendar cita: seleccionar clínica -> doctor -> paciente -> fecha/hora
            mostrar_clinicas()
            cid = input('Seleccione ID de clínica: ').strip()
            if not cid:
                print('ID inválido')
                pausa()
                continue
            docs = get_doctores_por_clinica(cid)
            if not docs:
                print('No hay doctores en esa clínica.')
                pausa()
                continue
            print('Doctores:')
            for d in docs:
                print(f'ID: {d[0]} | {d[1]} ({d[2]})')
            did = input('Seleccione ID de doctor: ').strip()
            if not did:
                print('ID inválido')
                pausa()
                continue
            mostrar_pacientes()
            pid = input('Seleccione ID de paciente: ').strip()
            if not pid:
                print('ID inválido')
                pausa()
                continue
            fecha = input('Fecha (YYYY-MM-DD): ')
            hora = input('Hora (HH:MM) (opcional): ')
            motivo = input('Motivo (opcional): ')
            cid_cita = agendar_cita(pid, did, fecha, hora or None, motivo or None)
            print(f'Cita agendada con ID {cid_cita}')
            pausa()
        elif opcion == '8':
            mostrar_citas_por_clinica()
            pausa()
        elif opcion == '9':
            buscar_paciente()
            pausa()
        elif opcion == '10':
            print('Saliendo...')
            break
        else:
            print('Opción inválida')


if __name__ == '__main__':
    menu()
