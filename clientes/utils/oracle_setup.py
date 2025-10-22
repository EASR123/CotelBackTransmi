import os
import urllib.request
import zipfile
from pathlib import Path

def setup_oracle_client():
    script_dir = Path(__file__).parent
    oracle_dir = script_dir / "oracle_client"

    if (oracle_dir / "oci.dll").exists():
        print("✓ Oracle Client ya está instalado")
        os.environ["PATH"] = str(oracle_dir) + ";" + os.environ.get("PATH", "")
        return True

    print(">>> Instalando Oracle Instant Client...")
    oracle_dir.mkdir(exist_ok=True)

    url = "https://download.oracle.com/otn_software/nt/instantclient/19800/instantclient-basic-windows.x64-19.8.0.0.0dbru.zip"
    zip_file = oracle_dir / "oracle_client.zip"

    try:
        print("  - Descargando Oracle Client...")
        urllib.request.urlretrieve(url, zip_file)

        print("  - Extrayendo archivos...")
        with zipfile.ZipFile(zip_file, 'r') as zip_ref:
            zip_ref.extractall(oracle_dir)

        subdir = oracle_dir / "instantclient_19_8"
        if subdir.exists():
            for file in subdir.iterdir():
                file.rename(oracle_dir / file.name)
            subdir.rmdir()

        zip_file.unlink()
        os.environ["PATH"] = str(oracle_dir) + ";" + os.environ.get("PATH", "")
        print("✓ Oracle Client instalado correctamente")
        return True

    except Exception as e:
        print(f"✗ Error instalando Oracle Client: {e}")
        return False