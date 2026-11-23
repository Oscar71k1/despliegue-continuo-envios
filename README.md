# Consulta de envíos

Repositorio Git de un laboratorio de despliegue continuo de la aplicación de seguimiento. Requiere Git en PATH y Python 3.9 o posterior. Los envíos son ficticios. Extraiga toda la carpeta, incluida .git. Desde su raíz:

1. Ejecute `python scripts/entorno.py` para registrar el intérprete de su equipo y el directorio de hooks.
2. Ejecute `python scripts/pipeline.py` para reconstruir y publicar la revisión actual.
3. Ejecute `python scripts/servidor.py` y abra http://127.0.0.1:8080/envios/ENV-001 o /salud. Ctrl+C detiene el servicio.
4. En otra terminal, cambie un estado válido en app/envios.json, ejecute `git add app/envios.json` y `git commit -m "Actualizar seguimiento"` en main. El hook dispara las pruebas y la publicación. Configure su identidad Git si es necesario.
5. Consulte .runtime/evidencia/pipeline.jsonl y http.jsonl. Un commit puede existir aunque falle la publicación. Corrija el registro y confirme el cambio. Para recuperar el contenido de una revisión conocida use `git restore --source=<hash> -- app/envios.json` y cree un nuevo commit.

El servicio lee el archivo activo en cada consulta. Cada versión incluye app/consulta.py y el catálogo del mismo commit. Los cambios en la lógica de consulta se activan en la siguiente petición. Solo los cambios en el anfitrión scripts/servidor.py requieren reiniciarlo. El repositorio y el directorio de producción deben admitir escritura únicamente de operadores de confianza. El pipeline crea servidores temporales en puertos libres para probar ambos directorios. El servidor persistente de consulta usa 8080. Ante ejecuciones simultáneas, la segunda falla al adquirir .runtime/en-curso. Reejecute el pipeline para publicar el último HEAD. Si el proceso terminó abruptamente, compruebe primero que no haya otra ejecución antes de retirar el directorio de bloqueo vacío.

Para revisar el ensayo entregado, consulte evidencia/ensayo.json. Los archivos de trabajo se regeneran localmente.
