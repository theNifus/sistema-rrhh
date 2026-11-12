import os
import zipfile
from pathlib import Path
from datetime import datetime

def export_portable_package():
    base_dir = Path(__file__).resolve().parent.parent
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    zip_filename = f"SISTEMA_RRHH_PORTABLE_{timestamp}.zip"
    zip_path = base_dir / zip_filename

    # Files and folders to exclude
    exclude_dirs = {".venv", "__pycache__", ".git", ".pytest_cache"}
    exclude_exts = {".pyc", ".pyo", ".zip"}

    print("=" * 60)
    print("[*] GENERANDO PAQUETE PORTABLE PARA OTRA PC...")
    print("=" * 60)

    count = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(base_dir):
            # Prune excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix.lower() in exclude_exts and file_path != base_dir / "data" / "rrhh.db":
                    continue
                
                rel_path = file_path.relative_to(base_dir)
                zf.write(file_path, arcname=str(rel_path))
                count += 1

    file_size_mb = round(zip_path.stat().st_size / (1024 * 1024), 2)
    print(f"[OK] Paquete generado exitosamente!")
    print(f"Archivo: {zip_path.name}")
    print(f"Tamano: {file_size_mb} MB ({count} archivos empaquetados)")
    print(f"Ubicacion: {zip_path}")
    print("=" * 60)
    print("-> Puedes copiar este archivo ZIP a un pendrive o Google Drive")
    print("   y descomprimirlo en la PC principal de la oficina.")
    print("=" * 60)

if __name__ == "__main__":
    export_portable_package()

