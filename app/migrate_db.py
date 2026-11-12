import sqlite3
from pathlib import Path
from app.config import DATA_DIR
from app.security import get_password_hash
from app.employee_migration import migrate_employee_identity
from app.permission_migration import migrate_user_permissions

def run_migration():
    db_path = DATA_DIR / "rrhh.db"
    if not db_path.exists():
        print("Base de datos aún no creada.")
        return

    migrate_user_permissions(db_path)
    migrate_employee_identity(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # 1. Update employees table
    cur.execute("PRAGMA table_info(employees)")
    cols = [r[1] for r in cur.fetchall()]

    new_emp_cols = [
        ("base_operativa", "TEXT DEFAULT 'Base Operativa 1'"),
        ("sector", "TEXT DEFAULT 'RRHH'"),
        ("professional_license_number", "TEXT"),
        ("professional_license_category", "TEXT"),
        ("professional_license_expiry", "DATE"),
    ]
    for col_name, col_def in new_emp_cols:
        if col_name not in cols:
            print(f"Agregando columna {col_name} a employees...")
            cur.execute(f"ALTER TABLE employees ADD COLUMN {col_name} {col_def}")

    # 2. Update users table
    cur.execute("PRAGMA table_info(users)")
    user_cols = [r[1] for r in cur.fetchall()]

    new_user_cols = [
        ("sector", "TEXT DEFAULT 'RRHH'"),
        ("base_operativa", "TEXT DEFAULT 'Todas'"),
    ]
    for col_name, col_def in new_user_cols:
        if col_name not in user_cols:
            print(f"Agregando columna {col_name} a users...")
            cur.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")

    # 3. Add sector-specific users if they don't exist
    cur.execute("SELECT username FROM users")
    existing_usernames = [r[0] for r in cur.fetchall()]

    sector_users = [
        ("choferes", "Sector Móviles y Choferes", "chofer123", "choferes", "Choferes", "Base Operativa 1"),
        ("medicos", "Coordinación Médica", "medico123", "medicos", "Médicos", "Todas"),
        ("enfermeros", "Sector Enfermería", "enfermero123", "enfermeros", "Enfermeros", "Base Operativa 2"),
        ("radio", "Despacho y Radioperadores", "radio123", "radioperadores", "Radioperadores", "Todas"),
        ("adminis", "Sector Administración", "adminis123", "administracion", "Administración", "Todas"),
        ("rrhh", "Coordinación de RRHH", "rrhh123", "rrhh", "RRHH", "Todas"),
    ]

    for uname, fname, pwd, role, sec, base in sector_users:
        if uname not in existing_usernames:
            print(f"Creando usuario de sector: {uname}...")
            hpwd = get_password_hash(pwd)
            cur.execute(
                "INSERT INTO users (username, full_name, hashed_password, role, sector, base_operativa, is_active, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, 1, datetime('now'))",
                (uname, fname, hpwd, role, sec, base)
            )

    # 4. Update existing sample employees to have realistic sectors and bases
    cur.execute("UPDATE employees SET base_operativa = 'Base Operativa 1', sector = 'RRHH' WHERE legajo = 'LEG-001'")
    cur.execute("UPDATE employees SET base_operativa = 'Base Operativa 2', sector = 'Administración' WHERE legajo = 'LEG-002'")
    cur.execute("UPDATE employees SET base_operativa = 'Base Operativa 1', sector = 'Administración' WHERE legajo = 'LEG-003'")
    cur.execute("UPDATE employees SET base_operativa = 'Base Operativa 2', sector = 'Choferes', professional_license_number = 'LIC-D3-4819', professional_license_category = 'D3 (Emergencias)', professional_license_expiry = date('now', '+20 days') WHERE legajo = 'LEG-004'")
    cur.execute("UPDATE employees SET base_operativa = 'Base Operativa 1', sector = 'Enfermeros', professional_license_number = 'MN-74921', professional_license_category = 'Enfermería Profesional' WHERE legajo = 'LEG-005'")

    conn.commit()
    conn.close()
    print("Migracion de esquema completada con exito!")

if __name__ == "__main__":
    run_migration()


