# Cómo colaborar

Para proponer una corrección, indicá la guía, el enlace y qué esperabas encontrar. Si se trata de una norma o de plazos, incluí la fuente oficial, la jurisdicción y la fecha. No adjuntes números de documento, domicilios, credenciales ni capturas sin anonimizar.

Para agregar una guía, enviá un cambio acotado con:

- Una entrada en `projects.json`: identificador único en minúsculas con guiones, nombre, tarea en infinitivo y descripción breve en español argentino e inglés (`task`, `task_en`, `description`, `description_en`), sin punto final, sitio HTTPS, repositorio público, instrucciones de colaboración, licencia de código abierto y nombre de ilustración WebP. No cambies identificadores publicados sin mantener las rutas antiguas.
- Imagen en `assets/` y sus créditos en `NOTICE.md`. Evitá texto indispensable dentro de imágenes. No uses marcas oficiales como garantía de respaldo.
- Fuentes primarias en la guía, responsable identificable, fecha de actualización cuando corresponda y distinción visible entre información y trámite. No recolectar datos personales sin necesidad.
- `python3 build.py` y `uv run tests.py` sin errores. Revisá móvil, escritorio, teclado y movimiento reducido. Probá manualmente las direcciones públicas, la licencia y las condiciones de los datos externos antes de integrar.

Proponé cambios de componentes en [enclaro/design](https://github.com/enclaro/design) y documentá el impacto en las guías. No edites `dist/` a mano.
