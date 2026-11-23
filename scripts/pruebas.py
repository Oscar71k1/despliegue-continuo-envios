import json
from threading import Thread
from urllib.request import urlopen
from urllib.error import HTTPError
from servidor import servidor

def verificar(archivo, revision):
    paquete = json.loads(archivo.read_bytes())
    envios = paquete["envios"]
    if not isinstance(envios, list) or not envios:
        raise ValueError("Se requiere al menos un envío")
    folios = set()
    for envio in envios:
        folio = envio["folio"]
        if not isinstance(folio, str) or not folio.startswith("ENV-") or not folio[4:].isascii() or not folio[4:].isdigit() or folio in folios:
            raise ValueError("Folio inválido o repetido")
        if envio["estado"] not in ("Registrado", "En tránsito", "Entregado"):
            raise ValueError("Estado fuera de catálogo")
        folios.add(folio)
    with servidor(archivo) as svc:
        hilo = Thread(target=svc.serve_forever, daemon=True)
        hilo.start()
        base = f"http://127.0.0.1:{svc.server_port}"
        try:
            for ruta, esperado in [("/salud", {"listo": True, "revision": revision}),
                                   ("/envios/"+envios[0]["folio"], envios[0])]:
                with urlopen(base+ruta, timeout=3) as respuesta:
                    if respuesta.status != 200 or json.load(respuesta) != esperado:
                        raise ValueError("Respuesta incorrecta en " + ruta)
            try:
                urlopen(base+"/envios/inexistente", timeout=3)
            except HTTPError as error:
                if error.code != 404 or json.load(error) != {"error": "Folio desconocido"}:
                    raise
            else:
                raise ValueError("Faltó el 404 esperado")
        finally:
            svc.shutdown()
            hilo.join()
