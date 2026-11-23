import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from pruebas import verificar

def reemplazar(destino, contenido):
    with NamedTemporaryFile(dir=destino.parent, delete=False) as temporal:
        temporal.write(contenido)
        nombre = Path(temporal.name)
    try:
        os.replace(nombre, destino)
    finally:
        nombre.unlink(missing_ok=True)

def desplegar(candidato, activo, revision):
    anterior = activo.read_bytes() if activo.exists() else None
    reemplazar(activo, candidato.read_bytes())
    try:
        verificar(activo, revision)
    except Exception:
        if anterior is None:
            activo.unlink()
        else:
            reemplazar(activo, anterior)
        raise
