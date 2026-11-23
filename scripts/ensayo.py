"""Comprueba el servicio y el rechazo de una publicación en un directorio temporal."""
import json
import tempfile
from pathlib import Path
from despliegue import desplegar
from entorno import ROOT, STATE
from pruebas import verificar

activo = STATE / "produccion/activo.json"
original = activo.read_bytes()
datos = json.loads(original)
verificar(activo, datos["revision"])
with tempfile.TemporaryDirectory() as carpeta:
    base = Path(carpeta)
    destino, candidato = base / "activo.json", base / "candidato.json"
    destino.write_bytes(original)
    datos["envios"][0]["estado"] = "Inválido"
    candidato.write_text(json.dumps(datos), encoding="utf-8")
    try:
        desplegar(candidato, destino, datos["revision"])
    except ValueError as error:
        if destino.read_bytes() != original:
            raise RuntimeError("La reversión alteró el archivo original")
        motivo = str(error)
    else:
        raise RuntimeError("El despliegue aceptó el estado inválido")

historial = (STATE / "evidencia/pipeline.jsonl").read_text(encoding="utf-8").splitlines()
resultado = {"publicacion": json.loads(historial[-1]), "consulta_http": "correcta",
             "ensayo_de_reversion": motivo, "version_anterior_identica": True}
(ROOT / "evidencia").mkdir(exist_ok=True)
(ROOT / "evidencia/ensayo.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
