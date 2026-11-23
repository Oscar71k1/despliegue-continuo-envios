"""Servicio HTTP local. Cada solicitud lee la versión activa completa."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
import json
import time
from entorno import STATE

class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, archivo, registro=None, **kwargs):
        self.archivo = archivo
        self.registro = registro
        super().__init__(*args, **kwargs)

    def do_GET(self):
        inicio = time.perf_counter()
        codigo = 200
        try:
            datos = json.loads(self.archivo.read_bytes())
            if self.path == "/salud":
                cuerpo = {"listo": True, "revision": datos["revision"]}
            elif self.path.startswith("/envios/"):
                folio = self.path.removeprefix("/envios/")
                cuerpo = next((e for e in datos["envios"] if e["folio"] == folio), None)
                if cuerpo is None:
                    codigo, cuerpo = 404, {"error": "Folio desconocido"}
            else:
                codigo, cuerpo = 404, {"error": "Ruta desconocida"}
        except (OSError, ValueError, KeyError):
            codigo, cuerpo = 503, {"error": "Versión no disponible"}
        raw = json.dumps(cuerpo, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
        if self.registro:
            evento = {"ts": time.time(), "codigo": codigo, "ms": round(1000*(time.perf_counter()-inicio), 3), "ruta": self.path.split("/")[1]}
            with self.registro.open("a", encoding="utf-8") as log:
                log.write(json.dumps(evento) + "\n")

def servidor(archivo, puerto=0, registro=None):
    return ThreadingHTTPServer(("127.0.0.1", puerto), partial(Handler, archivo=archivo, registro=registro))

if __name__ == "__main__":
    with servidor(STATE/"produccion/activo.json", 8080, STATE/"evidencia/http.jsonl") as svc:
        print("Consulta disponible en http://127.0.0.1:8080", flush=True)
        svc.serve_forever()
