"""Actualización local conservando ids, índices y referencias históricas."""
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from app.identity import normalize_dni


def migrate_employee_identity(db_path):
    db_path = Path(db_path)
    if not db_path.exists():
        return
    with sqlite3.connect(db_path) as db:
        columns = {r[1]: r for r in db.execute('PRAGMA table_info(employees)')}
        if not columns:
            return
        new_columns = {'employment_condition': 'TEXT', 'legal_regime': 'TEXT',
                       'recognized_seniority_date': 'DATE'}
        missing = {k: v for k, v in new_columns.items() if k not in columns}
        rebuild = bool(columns['legajo'][3])
        normalized, seen = [], {}
        for key, dni in db.execute('SELECT id, document_number FROM employees'):
            try:
                canonical = normalize_dni(dni)
            except ValueError as exc:
                raise ValueError(f'DNI inválido en registro interno {key}; corregir antes de migrar') from exc
            if canonical in seen:
                raise ValueError(f'DNI duplicado en registros internos {seen[canonical]} y {key}; no se migró')
            seen[canonical] = key
            if canonical != dni:
                normalized.append((canonical, key))
        empty_legajos = db.execute("SELECT COUNT(*) FROM employees WHERE legajo IS NOT NULL AND trim(legajo) = ''").fetchone()[0]
        work_status_changes = []
        if 'status' in columns:
            mapping = {'Licencia': 'Activo', 'Baja': 'Inactivo'}
            work_status_changes = [(mapping[status], key) for key, status in db.execute(
                "SELECT id,status FROM employees WHERE status IN ('Licencia','Baja')")]
        if not missing and not rebuild and not normalized and not empty_legajos and not work_status_changes:
            return
        # Backup SQLite coherente antes de cualquier cambio de esquema o dato.
        stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        backup = db_path.with_name(f'rrhh.antes-identidad-{stamp}.db')
        with sqlite3.connect(backup) as snapshot:
            db.backup(snapshot)
        db.execute('PRAGMA foreign_keys=OFF')
        try:
            db.execute('BEGIN IMMEDIATE')
            if rebuild:
                sql = db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='employees'").fetchone()[0]
                objects = db.execute("SELECT sql FROM sqlite_master WHERE tbl_name='employees' AND type IN ('index','trigger') AND sql IS NOT NULL").fetchall()
                # Reusar DDL existente preserva columnas adicionales y restricciones.
                sql, replaced = re.subn(r'(\blegajo\b\s+[^,]+?)\s+NOT\s+NULL', r'\1', sql, count=1, flags=re.I)
                if replaced != 1:
                    raise ValueError('No se pudo adaptar la columna legajo; se conserva la base original')
                sql = re.sub(r'CREATE TABLE\s+["`\[]?employees["`\]]?', 'CREATE TABLE employees_identity_new', sql, count=1, flags=re.I)
                db.execute(sql)
                names = ', '.join('"' + name.replace('"', '""') + '"' for name in columns)
                db.execute(f'INSERT INTO employees_identity_new ({names}) SELECT {names} FROM employees')
                db.execute('DROP TABLE employees')
                db.execute('ALTER TABLE employees_identity_new RENAME TO employees')
                for (object_sql,) in objects:
                    db.execute(object_sql)
            for name, sql_type in missing.items():
                db.execute(f'ALTER TABLE employees ADD COLUMN {name} {sql_type}')
            db.executemany('UPDATE employees SET document_number=? WHERE id=?', normalized)
            if work_status_changes:
                db.executemany('UPDATE employees SET status=? WHERE id=?', work_status_changes)
            db.execute("UPDATE employees SET legajo=NULL WHERE trim(legajo) = ''")
            if db.execute('PRAGMA foreign_key_check').fetchall():
                raise ValueError('Referencias históricas inconsistentes; se canceló la migración')
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.execute('PRAGMA foreign_keys=ON')

