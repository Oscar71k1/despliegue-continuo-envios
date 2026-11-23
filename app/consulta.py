"""Contrato público de consulta de envíos, desplegado junto con los datos."""
def consultar(ruta, paquete):
    if ruta == "/salud":
        return 200, {"listo": True, "revision": paquete["revision"]}
    if ruta.startswith("/envios/"):
        folio = ruta.removeprefix("/envios/")
        for envio in paquete["envios"]:
            if envio["folio"] == folio:
                return 200, envio
        return 404, {"error": "Folio desconocido"}
    return 404, {"error": "Ruta desconocida"}
