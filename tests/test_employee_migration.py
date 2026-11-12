import sqlite3
from pathlib import Path
import pytest
from app import migrate_db


def legacy_database(tmp_path):
    path = tmp_path / 'rrhh.db'
    with sqlite3.connect(path) as db:
        db.executescript('''
            CREATE TABLE employees (id INTEGER PRIMARY KEY, legajo TEXT NOT NULL UNIQUE,
                document_number TEXT NOT NULL UNIQUE, first_name TEXT, last_name TEXT,
                sector TEXT, base_operativa TEXT, professional_license_number TEXT,
                professional_license_category TEXT, professional_license_expiry DATE);
            CREATE TABLE employee_events (id INTEGER PRIMARY KEY,
                employee_id INTEGER REFERENCES employees(id) ON DELETE CASCADE, title TEXT);
            CREATE TABLE employee_overtimes (id INTEGER PRIMARY KEY,
                employee_id INTEGER REFERENCES employees(id) ON DELETE CASCADE, hours_50 REAL);
            CREATE TABLE users (username TEXT);
            INSERT INTO employees VALUES (7,'OLD','30.123.456','Ana','Prueba',NULL,NULL,NULL,NULL,NULL);
            INSERT INTO employee_events VALUES (4,7,'Entrega');
            INSERT INTO employee_overtimes VALUES (9,7,2);
        ''')
        db.executemany('INSERT INTO users VALUES (?)', [(u,) for u in ('choferes','medicos','enfermeros','radio','adminis','rrhh')])
    return path


def test_migration_preserves_history_and_allows_missing_legajo(tmp_path, monkeypatch):
    path = legacy_database(tmp_path)
    monkeypatch.setattr(migrate_db, 'DATA_DIR', tmp_path)
    migrate_db.run_migration()
    with sqlite3.connect(path) as db:
        info = {r[1]:r for r in db.execute('PRAGMA table_info(employees)')}
        assert info['legajo'][3] == 0
        assert 'recognized_seniority_date' in info
        assert db.execute('SELECT id,document_number FROM employees').fetchall() == [(7,'30123456')]
        db.execute('UPDATE employees SET legajo=NULL WHERE id=7')
        db.execute("INSERT INTO employees (id,document_number) VALUES (8,'30123457')")
        assert db.execute('SELECT employee_id FROM employee_events').fetchall() == [(7,)]
        assert db.execute('SELECT employee_id FROM employee_overtimes').fetchall() == [(7,)]
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []
    migrate_db.run_migration()
    assert list(tmp_path.glob('rrhh.antes-identidad-*.db'))


def test_migration_stops_on_normalized_dni_collision_without_losing_data(tmp_path, monkeypatch):
    path = legacy_database(tmp_path)
    with sqlite3.connect(path) as db:
        db.execute("INSERT INTO employees (id,legajo,document_number) VALUES (8,'OTHER','30123456')")
    monkeypatch.setattr(migrate_db, 'DATA_DIR', tmp_path)
    with pytest.raises(ValueError, match='DNI'):
        migrate_db.run_migration()
    with sqlite3.connect(path) as db:
        assert db.execute('SELECT COUNT(*) FROM employees').fetchone()[0] == 2
        assert db.execute('SELECT title FROM employee_events').fetchone()[0] == 'Entrega'


def test_legacy_leave_is_not_employment_inactivity(tmp_path, monkeypatch):
    path = legacy_database(tmp_path)
    with sqlite3.connect(path) as db:
        db.execute('ALTER TABLE employees ADD COLUMN status TEXT')
        db.execute("UPDATE employees SET status='Licencia'")
        db.execute("INSERT INTO employees (id,legajo,document_number,status) VALUES (8,'OLD2','30123457','Baja')")
    monkeypatch.setattr(migrate_db, 'DATA_DIR', tmp_path)
    migrate_db.run_migration()
    with sqlite3.connect(path) as db:
        assert db.execute('SELECT id,status FROM employees ORDER BY id').fetchall() == [(7,'Activo'),(8,'Inactivo')]
        assert db.execute('SELECT employee_id FROM employee_events').fetchone()[0] == 7

