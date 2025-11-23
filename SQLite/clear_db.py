import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")

if not os.path.exists(DB_PATH):
    print(f"Archivo de base de datos no encontrado: {DB_PATH}")
    raise SystemExit(1)

# Backup
now = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = DB_PATH + f".bak_{now}"
shutil.copy2(DB_PATH, backup_path)
print(f"Backup creado en: {backup_path}")

# Conectar y mostrar conteos antes
con = sqlite3.connect(DB_PATH)
cur = con.cursor()

def count(table):
    try:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        return cur.fetchone()[0]
    except Exception:
        return None

tables = ["citas", "doctores", "pacientes", "clinicas"]
print("Conteos antes:")
for t in tables:
    print(f" - {t}: {count(t)}")

# Ejecutar borrado en orden dependiente
try:
    cur.execute("DELETE FROM citas;")
    cur.execute("DELETE FROM doctores;")
    cur.execute("DELETE FROM pacientes;")
    cur.execute("DELETE FROM clinicas;")
    con.commit()
    # Reindex/compact
    cur.execute("VACUUM;")
    con.commit()
    print("Tablas vaciadas correctamente.")
except Exception as e:
    print("Error al vaciar tablas:", e)
    con.rollback()
finally:
    print("Conteos después:")
    for t in tables:
        print(f" - {t}: {count(t)}")
    con.close()

print("Operación completada.")
