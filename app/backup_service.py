"""Consistent SQLite snapshots and hourly, independently retained archives."""
import json
import os
import shutil
import sqlite3
import threading
import zipfile
from datetime import datetime, timezone, timedelta
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory, NamedTemporaryFile

from app.config import DATA_DIR, STORAGE_DIR, BACKUPS_DIR

_GENERATION_LOCK = threading.RLock()
AUTO_PREFIX = "backup_rrhh_auto_"


@lru_cache(maxsize=256)
def _validated_archive(path, size, mtime_ns):
    # Metadata arguments invalidate results whenever a published archive changes.
    try:
        with zipfile.ZipFile(path) as archive:
            return {'rrhh.db', 'manifest.json'}.issubset(archive.namelist()) and archive.testzip() is None
    except (OSError, zipfile.BadZipFile, EOFError, RuntimeError):
        return False


def valid_archive(path):
    try:
        candidate = Path(path)
        if candidate.is_symlink() or not candidate.is_file():
            return False
        metadata = candidate.stat()
        return _validated_archive(str(candidate.resolve()), metadata.st_size, metadata.st_mtime_ns)
    except OSError:
        return False


def automatic_archive(path):
    try:
        datetime.strptime(path.stem[len(AUTO_PREFIX):], '%Y%m%d_%H%M%S_%f')
        with zipfile.ZipFile(path) as archive:
            return json.loads(archive.read('manifest.json')).get('automatic') is True
    except (ValueError, KeyError, OSError, zipfile.BadZipFile, AttributeError, TypeError):
        return False


def completed_archives(directory, automatic=False):
    prefix = AUTO_PREFIX if automatic else 'backup_rrhh_'
    return sorted((p for p in Path(directory).glob(prefix + '*.zip')
                   if not p.is_symlink() and p.is_file() and valid_archive(p)
                   and (not automatic or automatic_archive(p))), key=lambda p: p.name if automatic else p.stat().st_mtime_ns, reverse=True)


def configured_drive():
    from app.database import SessionLocal
    from app.models.setting import SystemSetting
    with SessionLocal() as db:
        setting = db.query(SystemSetting).filter(SystemSetting.key == 'custom_drive_path').first()
        return setting.value if setting else ''


class BackupScheduler:
    def __init__(self, db_path=None, storage_dir=None, backups_dir=None, drive_provider=None, clock=None, interval_seconds=3600, retention=10):
        self.db_path = Path(db_path or DATA_DIR / 'rrhh.db')
        self.storage_dir = Path(storage_dir or STORAGE_DIR)
        self.backups_dir = Path(backups_dir or BACKUPS_DIR)
        self.drive_provider = drive_provider or configured_drive
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.interval_seconds = interval_seconds
        self.retention = retention
        self.last_error = None
        self.drive_error = None
        self.pending = None
        self._manual_pending = {}
        self._stop = threading.Event()
        self._thread = None
        self.last_success = None
        archives = completed_archives(self.backups_dir, True)
        if archives:
            try:
                self.last_success = datetime.strptime(archives[0].stem[len(AUTO_PREFIX):], '%Y%m%d_%H%M%S_%f').replace(tzinfo=timezone.utc)
                self.pending = archives[0]
            except ValueError:
                pass

    def _check_stop(self):
        if threading.current_thread() is self._thread and self._stop.is_set():
            raise InterruptedError('Respaldo detenido por cierre del servidor')

    def _transfer(self, source, destination):
        while True:
            self._check_stop()
            chunk = source.read(1024 * 1024)
            if not chunk:
                break
            destination.write(chunk)

    def _backlog(self, drive):
        if not drive:
            return []
        sources = {p.name: p for p in completed_archives(self.backups_dir, True)}
        sources.update({name: path for name, path in list(self._manual_pending.items()) if path.is_file()})
        return [path for name, path in sorted(sources.items(), key=lambda item: item[1].stat().st_mtime_ns)
                if not valid_archive(Path(drive) / name)]

    def _retry_deliveries(self):
        drive = self.drive_provider()
        if not drive:
            self.pending = None
            self.drive_error = None
            return
        for source in self._backlog(drive):
            self._check_stop()
            if not self._copy_drive(source, drive):
                break
        remaining = self._backlog(drive)
        self.pending = remaining[0] if remaining else None

    def status(self):
        drive = self.drive_provider()
        return dict(enabled=True, interval_seconds=self.interval_seconds, retention=self.retention,
                    last_success=self.last_success.isoformat() if self.last_success else None,
                    next_run=(self.last_success + timedelta(seconds=self.interval_seconds)).isoformat() if self.last_success else None,
                    last_error=self.last_error, drive_error=self.drive_error if drive else None,
                    drive_pending=bool(self._backlog(drive)))

    def _retain(self, directory):
        for old in completed_archives(directory, True)[self.retention:]:
            old.unlink()

    def _copy_drive(self, source, drive):
        if not drive:
            self.pending = None
            self.drive_error = None
            return ''
        destination = Path(drive) / source.name
        temporary = None
        try:
            if not Path(drive).is_dir():
                raise OSError('La carpeta de destino no está disponible')
            if destination.is_symlink():
                raise OSError('El archivo de destino es un enlace simbólico')
            if source.resolve() == destination.resolve():
                self.pending = None
                self.drive_error = None
                return str(destination)
            with NamedTemporaryFile(dir=drive, prefix='.backup-', suffix='.tmp', delete=False) as file:
                temporary = Path(file.name)
            with source.open('rb') as input_file, temporary.open('wb') as output_file:
                self._transfer(input_file, output_file)
            shutil.copystat(source, temporary)
            if not valid_archive(temporary):
                raise OSError('El archivo copiado no superó la validación ZIP')
            os.replace(temporary, destination)
            self.pending = None
            self._manual_pending.pop(source.name, None)
            self.drive_error = None
            if source.name.startswith(AUTO_PREFIX):
                self._retain(Path(drive))
            return str(destination)
        except Exception as error:
            self.pending = source
            if not source.name.startswith(AUTO_PREFIX):
                self._manual_pending[source.name] = source
            self.drive_error = str(error)
            return ''
        finally:
            if temporary and temporary.exists():
                temporary.unlink()

    def create(self, manifest=None, automatic=False, drive_path=None):
        with _GENERATION_LOCK:
            now = self.clock().astimezone(timezone.utc)
            self.backups_dir.mkdir(parents=True, exist_ok=True)
            prefix = AUTO_PREFIX if automatic else 'backup_rrhh_'
            filename = prefix + now.strftime('%Y%m%d_%H%M%S_%f') + '.zip'
            target = self.backups_dir / filename
            with TemporaryDirectory(prefix='.backup-', dir=self.backups_dir) as temporary:
                snapshot = Path(temporary) / 'rrhh.db'
                if not self.db_path.is_file():
                    raise FileNotFoundError('Base de datos no encontrada para respaldar')
                with sqlite3.connect(self.db_path.resolve().as_uri() + '?mode=ro', uri=True) as source:
                    with sqlite3.connect(snapshot) as destination:
                        source.backup(destination, pages=256, progress=lambda *_: self._check_stop())
                        if destination.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                            raise OSError('El snapshot SQLite no superó la comprobación de integridad')
                archive_path = Path(temporary) / 'archive.tmp'
                details = dict(manifest or {}, version='1.0.0', created_at=now.isoformat(), automatic=automatic)
                with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as archive:
                    with snapshot.open('rb') as input_file, archive.open('rrhh.db', 'w', force_zip64=True) as output_file:
                        self._transfer(input_file, output_file)
                    archive.writestr('manifest.json', json.dumps(details, ensure_ascii=False, indent=2))
                    for name in ('documents', 'branding'):
                        for path in sorted((self.storage_dir / name).rglob('*')):
                            if path.is_file() and not path.is_symlink():
                                with path.open('rb') as input_file, archive.open(str(Path('storage') / path.relative_to(self.storage_dir)), 'w', force_zip64=True) as output_file:
                                    self._transfer(input_file, output_file)
                if not valid_archive(archive_path):
                    raise OSError('El respaldo no superó la validación ZIP')
                os.replace(archive_path, target)
            if automatic:
                self.last_success = now
                self.last_error = None
                try:
                    self._retain(self.backups_dir)
                except OSError as error:
                    self.last_error = f'No se pudo completar la retención local: {error}'
            drive = self.drive_provider() if drive_path is None else drive_path
            destination = self._copy_drive(target, drive)
            return dict(message='Copia de seguridad generada con éxito', filename=filename,
                        size_mb=round(target.stat().st_size / (1024 * 1024), 2), local_path=str(target),
                        copied_to_drive=bool(destination), drive_destination=destination,
                        status='local_and_drive' if destination else ('local_only' if not drive else 'drive_error'))

    def tick(self):
        with _GENERATION_LOCK:
            try:
                self._retry_deliveries()
                if self.last_success is None or self.clock() >= self.last_success + timedelta(seconds=self.interval_seconds):
                    self.create(automatic=True)
            except Exception as error:
                self.last_error = str(error)

    def _run(self):
        while not self._stop.is_set():
            self.tick()
            self._stop.wait(60)

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name='rrhh-backups', daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join()


_scheduler = None


def get_backup_scheduler():
    global _scheduler
    if _scheduler is None:
        _scheduler = BackupScheduler()
    return _scheduler


def start_backup_scheduler():
    get_backup_scheduler().start()


def stop_backup_scheduler():
    if _scheduler:
        _scheduler.stop()
