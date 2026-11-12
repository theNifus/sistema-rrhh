import sqlite3
import zipfile
from datetime import datetime, timezone, timedelta

from app.backup_service import BackupScheduler, completed_archives


def test_streamed_members_support_zip64(tmp_path, monkeypatch):
    scheduler, connection, _, _ = setup_scheduler(tmp_path)
    (scheduler.storage_dir / 'documents' / 'large.bin').write_bytes(b'x' * 4096)
    monkeypatch.setattr(zipfile, 'ZIP64_LIMIT', 1024)
    scheduler.tick()
    assert scheduler.last_error is None
    archives = completed_archives(scheduler.backups_dir, True)
    assert len(archives) == 1
    with zipfile.ZipFile(archives[0]) as archive:
        assert archive.read('storage/documents/large.bin') == b'x' * 4096
    connection.close()


def setup_scheduler(tmp_path):
    db = tmp_path / 'source.db'
    connection = sqlite3.connect(db)
    connection.execute('PRAGMA journal_mode=WAL')
    connection.execute('CREATE TABLE sample(value TEXT)')
    connection.execute("INSERT INTO sample VALUES ('committed in WAL')")
    connection.commit()
    storage = tmp_path / 'storage'
    for folder in ('documents', 'branding', 'temp'):
        (storage / folder).mkdir(parents=True)
        (storage / folder / 'file').write_text(folder)
    drive = tmp_path / 'drive'
    drive.mkdir()
    now = [datetime(2026, 11, 12, tzinfo=timezone.utc)]
    scheduler = BackupScheduler(db, storage, tmp_path / 'backups', lambda: str(drive), lambda: now[0])
    return scheduler, connection, now, drive


def test_snapshot_wal_scope_and_restart(tmp_path):
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    scheduler.tick()
    backups = completed_archives(scheduler.backups_dir, True)
    assert len(backups) == 1
    with zipfile.ZipFile(backups[0]) as archive:
        assert set(archive.namelist()) == {'rrhh.db', 'manifest.json', 'storage/documents/file', 'storage/branding/file'}
        snapshot = tmp_path / 'snapshot.db'
        snapshot.write_bytes(archive.read('rrhh.db'))
    with sqlite3.connect(snapshot) as db:
        assert db.execute('SELECT value FROM sample').fetchone()[0] == 'committed in WAL'
    restarted = BackupScheduler(scheduler.db_path, scheduler.storage_dir, scheduler.backups_dir, lambda: str(drive), lambda: now[0])
    restarted.tick()
    assert len(completed_archives(scheduler.backups_dir, True)) == 1
    now[0] += timedelta(hours=8)
    restarted.tick()
    assert len(completed_archives(scheduler.backups_dir, True)) == 2
    connection.close()


def test_retention_preserves_manual_and_unrelated(tmp_path):
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    manual = scheduler.create()
    (drive / 'unrelated.zip').write_text('leave me')
    for _ in range(12):
        scheduler.tick()
        now[0] += timedelta(hours=1)
    assert len(completed_archives(scheduler.backups_dir, True)) == 10
    assert len(completed_archives(drive, True)) == 10
    assert (scheduler.backups_dir / manual['filename']).exists()
    assert (drive / manual['filename']).exists()
    assert (drive / 'unrelated.zip').read_text() == 'leave me'
    connection.close()


def test_drive_failure_retries_without_new_snapshot(tmp_path):
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    drive.rmdir()
    scheduler.tick()
    assert scheduler.status()['drive_pending']
    assert scheduler.status()['drive_error']
    assert len(completed_archives(scheduler.backups_dir, True)) == 1
    drive.mkdir()
    scheduler.tick()
    assert not scheduler.status()['drive_pending']
    assert scheduler.status()['drive_error'] is None
    assert len(completed_archives(drive, True)) == 1
    assert len(completed_archives(scheduler.backups_dir, True)) == 1
    connection.close()


def test_failed_archive_keeps_last_good(tmp_path, monkeypatch):
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    scheduler.tick()
    original = completed_archives(scheduler.backups_dir, True)[0]
    now[0] += timedelta(hours=1)
    monkeypatch.setattr('app.backup_service.valid_archive', lambda path: False)
    scheduler.tick()
    assert scheduler.last_error
    assert original.exists()
    assert (drive / original.name).exists()
    assert list(scheduler.backups_dir.glob('*.zip')) == [original]
    connection.close()


def test_retention_ignores_impostor_archives_and_symlinks(tmp_path):
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    scheduler.tick()
    original = completed_archives(scheduler.backups_dir, True)[0]
    impostor = scheduler.backups_dir / 'backup_rrhh_auto_not-a-date.zip'
    impostor.write_bytes(original.read_bytes())
    link = scheduler.backups_dir / 'backup_rrhh_auto_20200101_000000_000000.zip'
    link.symlink_to(original)
    for _ in range(11):
        now[0] += timedelta(hours=1)
        scheduler.tick()
    assert impostor.exists()
    assert link.is_symlink()
    assert len(completed_archives(scheduler.backups_dir, True)) == 10
    connection.close()


def test_ticks_serialize_and_unconfigured_drive_is_not_error(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    scheduler.drive_provider = lambda: ''
    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(lambda _: scheduler.tick(), range(3)))
    assert len(completed_archives(scheduler.backups_dir, True)) == 1
    assert scheduler.status()['drive_error'] is None
    assert scheduler.status()['drive_pending'] is False
    connection.close()


def test_local_retention_failure_still_copies_new_backup(tmp_path, monkeypatch):
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    original_retain = scheduler._retain
    def fail_local(directory):
        if directory == scheduler.backups_dir:
            raise OSError('cleanup blocked')
        return original_retain(directory)
    monkeypatch.setattr(scheduler, '_retain', fail_local)
    scheduler.tick()
    assert len(completed_archives(drive, True)) == 1
    assert scheduler.last_success == now[0]
    assert 'retención local' in scheduler.last_error
    assert not scheduler.status()['drive_pending']
    connection.close()


def test_archive_validation_cache_invalidates_when_file_changes(tmp_path, monkeypatch):
    from app.backup_service import valid_archive
    archive_path = tmp_path / 'backup_rrhh_test.zip'
    def write_archive(value):
        with zipfile.ZipFile(archive_path, 'w') as archive:
            archive.writestr('rrhh.db', value)
            archive.writestr('manifest.json', '{}')
    write_archive('initial')
    calls = []
    original = zipfile.ZipFile.testzip
    def count_validation(archive):
        calls.append(archive.filename)
        return original(archive)
    monkeypatch.setattr(zipfile.ZipFile, 'testzip', count_validation)
    assert valid_archive(archive_path)
    assert valid_archive(archive_path)
    assert len(calls) == 1
    write_archive('changed contents with different size')
    assert valid_archive(archive_path)
    assert len(calls) == 2
    link = tmp_path / 'link.zip'
    link.symlink_to(archive_path)
    assert not valid_archive(link)


def test_drive_recovers_all_retained_automatic_backups_after_long_outage(tmp_path):
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    drive.rmdir()
    for _ in range(3):
        scheduler.tick()
        now[0] += timedelta(hours=1)
    scheduler.create()  # A failed manual delivery must preserve the automatic backlog.
    now[0] -= timedelta(minutes=30)
    drive.mkdir()
    scheduler.tick()
    assert len(completed_archives(drive, True)) == 3
    assert len(completed_archives(scheduler.backups_dir, True)) == 3
    connection.close()


def test_stop_waits_for_worker_and_allows_restart(tmp_path, monkeypatch):
    import threading
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    entered = threading.Event()
    exited = threading.Event()
    def slow_tick():
        entered.set()
        scheduler._stop.wait()
        exited.set()
    monkeypatch.setattr(scheduler, 'tick', slow_tick)
    scheduler.start()
    assert entered.wait(2)
    scheduler.stop()
    assert exited.is_set()
    assert not scheduler._thread.is_alive()
    entered.clear()
    scheduler.start()
    assert entered.wait(2)
    scheduler.stop()
    connection.close()


def test_restart_recovers_drive_backlog(tmp_path):
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    drive.rmdir()
    scheduler.tick()
    now[0] += timedelta(hours=1)
    scheduler.tick()
    drive.mkdir()
    restarted = BackupScheduler(scheduler.db_path, scheduler.storage_dir, scheduler.backups_dir,
                                lambda: str(drive), lambda: now[0])
    restarted.tick()
    assert len(completed_archives(drive, True)) == 2
    assert not restarted.status()['drive_pending']
    connection.close()


def test_stop_interrupts_in_progress_snapshot_then_restarts(tmp_path, monkeypatch):
    import threading
    scheduler, connection, now, drive = setup_scheduler(tmp_path)
    entered = threading.Event()
    original_transfer = scheduler._transfer
    def slow_transfer(source, destination):
        entered.set()
        scheduler._stop.wait(2)
        original_transfer(source, destination)
    monkeypatch.setattr(scheduler, '_transfer', slow_transfer)
    scheduler.start()
    assert entered.wait(2)
    scheduler.stop()
    assert not scheduler._thread.is_alive()
    assert not completed_archives(scheduler.backups_dir, True)
    monkeypatch.setattr(scheduler, '_transfer', original_transfer)
    scheduler.start()
    # Wait for the backup itself, without polling or sleeping a whole tick.
    with __import__('concurrent.futures').futures.ThreadPoolExecutor() as executor:
        executor.submit(scheduler.tick).result(timeout=3)
    scheduler.stop()
    assert len(completed_archives(scheduler.backups_dir, True)) == 1
    connection.close()
