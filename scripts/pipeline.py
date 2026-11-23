from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import subprocess
from time import perf_counter
from entorno import ROOT, STATE, preparar
from despliegue import desplegar, reemplazar
from pruebas import verificar

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

@contextmanager
def exclusivo():
    bloqueo = STATE / "en-curso"
    bloqueo.mkdir()
    try:
        yield
    finally:
        bloqueo.rmdir()

def ejecutar():
    preparar()
    with exclusivo():
        if git("symbolic-ref", "--short", "HEAD").strip() != b"main":
            raise RuntimeError("La liberación requiere main")
        revision = git("rev-parse", "HEAD").decode().strip()
        inicio = perf_counter()
        registro = {"revision": revision, "utc": datetime.now(timezone.utc).isoformat()}
        try:
            datos = json.loads(git("show", revision+":app/envios.json"))
            datos["codigo"] = git("show", revision+":app/consulta.py").decode("utf-8")
            datos["revision"] = revision
            raw = json.dumps(datos, ensure_ascii=False, sort_keys=True).encode()
            candidato = STATE/"liberacion"/(revision+".json")
            reemplazar(candidato, raw)
            verificar(candidato, revision)
            activo = STATE/"produccion/activo.json"
            desplegar(candidato, activo, revision)
            registro.update(resultado="publicado", sha256=hashlib.sha256(activo.read_bytes()).hexdigest())
        except Exception as error:
            registro.update(resultado="fallido", error=str(error))
            raise
        finally:
            registro["segundos"] = round(perf_counter()-inicio, 3)
            with (STATE/"evidencia/pipeline.jsonl").open("a", encoding="utf-8") as log:
                log.write(json.dumps(registro)+"\n")
            print(json.dumps(registro))

if __name__ == "__main__":
    ejecutar()
