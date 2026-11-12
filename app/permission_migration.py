"""Add nullable user permissions without altering existing role access."""
import sqlite3
from datetime import datetime
from pathlib import Path


def migrate_user_permissions(db_path):
    path = Path(db_path)
    if not path.exists():
        return None
    with sqlite3.connect(path) as connection:
        columns = {row[1] for row in connection.execute('PRAGMA table_info(users)')}
        if not columns or 'sector_permissions' in columns:
            return None
        backup = path.with_name(f'{path.name}.permissions-{datetime.now().strftime("%Y%m%d_%H%M%S_%f")}.bak')
        with sqlite3.connect(backup) as target:
            connection.backup(target)
        connection.execute('ALTER TABLE users ADD COLUMN sector_permissions JSON')
        connection.commit()
    return backup
