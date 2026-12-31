# En Claro

Sitios independientes para entender la Argentina y participar. No es un sitio oficial. El índice se puede usar sin conexión; cada guía abre su sitio original.

Solo en `estadoenclaro.com` se cuentan cargas y clics en las guías y en Código abierto. Se guardan totales diarios separados por país aproximado, tipo de dispositivo, canal de origen y acción. No usamos cookies ni identificadores para estas métricas. Cloudflare procesa la conexión; los contadores no guardan IP, URL, texto ni historiales individuales. Se omite el envío con GPC o Do Not Track, en vistas previas y sin conexión local. La primera inserción de cada día descarta los totales de más de 90 días.

| Guía | Sitio | Código |
| --- | --- | --- |
| Votar desde el exterior | [Empadronate](https://empadronate.com/) | [GitHub · MIT](https://github.com/enclaro/empadronate) |
| Entender qué normas cambiaron | [Desregulación](https://desregulacion.com/) | [GitHub · MIT](https://github.com/enclaro/Disregulation) |

## Probar y publicar

```sh
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Python 3.10 o superior. Abrí http://127.0.0.1:8080/ o directamente `dist/index.html`. Para las pruebas de navegador: `uv run tests.py` con Chromium instalado. El paisaje ya viene renderizado. `uv run src/collage.py` recompone el cielo, el sol, las montañas y el agua a partir de `assets/andes.webp`. Para redibujar también la lámina original, ejecutá antes `uv run src/andes.py`. Después, `python3 build.py` incorpora las capas al HTML.

Publicá únicamente `dist/` de una compilación limpia en un host estático con HTTPS. Cada entrada publica una ruta `/<slug>/` con redirección HTML y enlace de respaldo al sitio existente. Si el host permite redirecciones HTTP, preferí una 302 a la dirección `site` del catálogo. Nunca reenvíes parámetros ni identificadores de consulta. Cada sitio sigue administrando sus propios datos y servicios.

## Sumar un proyecto

Agregá un objeto en `projects.json` y una ilustración WebP en `assets/`. El compilador genera el enlace ilustrado, la ruta y la copia pública del catálogo. Ver [Cómo colaborar](CONTRIBUTING.md).

## Idiomas y diseño

El índice se abre en español argentino. Usá el interruptor **ES/EN** o agregá `#en` a la dirección para leer la versión en inglés. El índice envía `?lang=en` a las guías cuando se elige inglés. «Código abierto» lleva directamente a [la organización](https://github.com/enclaro). Los títulos y las bajadas no llevan punto final.

El código fuente de los componentes y la muestra están en [enclaro/design](https://github.com/enclaro/design). La hoja en `vendor/` incorpora la tipografía y se puede usar sin conexión. `vendor/design.json` identifica la versión exacta. Para incorporar cambios desde una copia revisada y sin cambios locales de ese repositorio:

```sh
python3 build.py --design ../enclaro-design
uv run tests.py
```

## Proyecto abierto

Código original: [MIT](LICENSE). Tipografía: [SIL OFL](assets/OFL.txt). Créditos, ilustraciones y límites de las licencias: [NOTICE.md](NOTICE.md). No se publican datos personales en este repositorio. Para problemas de seguridad no uses un issue público con datos sensibles; avisá en privado al responsable del sitio afectado.

## Vista previa animada

Para publicar, generá `dist/` con `python3 build.py --web`. El modo web sirve las ilustraciones por separado y deja la página por debajo de 1 MB. El comando sin `--web` conserva la versión sin conexión.

Para volver a generar el video de seis segundos, ejecutá `uv run scripts/share_motion.py` con Chromium y FFmpeg instalados. Los clientes que no leen `og:video` pueden usar la imagen JPEG de `og:image`.
