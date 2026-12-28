# En Claro

Guías cívicas independientes para la Argentina. No es un sitio oficial. El índice se puede usar sin conexión; cada guía abre su sitio original. No hay buscador remoto, rastreo ni dependencias de red en el índice.

| Guía | Sitio | Código |
| --- | --- | --- |
| Votar desde el exterior | [Empadronate](https://empadronate.com/) | [GitHub · MIT](https://github.com/GianlucaMinoprio/empadronate) |
| Entender qué normas cambiaron | [Desregulación](https://desregulacion.com/) | [GitHub · MIT](https://github.com/GianlucaMinoprio/Disregulation) |

## Probar y publicar

```sh
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Python 3.10 o superior. Abrí http://127.0.0.1:8080/ o directamente `dist/index.html`. Para las pruebas de navegador: `uv run tests.py` con Chromium instalado. El paisaje ya viene renderizado; para redibujarlo, `uv run src/andes.py` y después `python3 build.py`.

Publicá únicamente `dist/` de una compilación limpia en un host estático con HTTPS. El dominio `enclaro.ar` es una propuesta, no un requisito ni una dirección confirmada. Cada entrada publica una ruta `/<slug>/` con redirección HTML y enlace de respaldo al sitio existente. Si el host permite redirecciones HTTP, preferí una 302 a la dirección `site` del catálogo. Nunca reenvíes parámetros ni identificadores de consulta. Cada sitio sigue administrando sus propios datos y servicios.

## Sumar un proyecto

Agregá un objeto en `projects.json` y una ilustración WebP en `assets/`. El compilador genera la tarjeta, la lista de repositorios, el menú, la ruta y la copia pública del catálogo. Ver [Cómo colaborar](CONTRIBUTING.md).

## Adoptar el sistema

`design/enclaro.css` es la fuente. `dist/enclaro.css` es un archivo portátil que incluye Instrument Sans y su licencia. Copialo a cada proyecto desde una versión revisada, sin depender del dominio del índice. Importá la hoja una sola vez y aplicá `.ec` en un contenedor acotado, no a la página entera de un sitio existente. El selector nativo de guías está en `dist/network.html`; se inserta en el encabezado o pie de la guía. Antes de incluirlo en un sitio externo, configurá su enlace al índice como indica [la guía de diseño](design/README.md).

## Proyecto abierto

Código original: [MIT](LICENSE). Tipografía: [SIL OFL](assets/OFL.txt). Créditos, ilustraciones y límites de las licencias: [NOTICE.md](NOTICE.md). No se publican datos personales en este repositorio. Para problemas de seguridad no uses un issue público con datos sensibles; avisá en privado al responsable del sitio afectado.
