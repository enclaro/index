# En Claro · sistema 0.1

El índice es la referencia visual. La navegación «Sistema de diseño» muestra componentes reales y permite descargar la hoja portátil. Usar la misma versión en todas las guías y revisar los cambios con capturas, sin importar recursos en caliente desde otro dominio.

## Elementos compartidos

- `--ec-paper` y `--ec-ink`: fondo y texto. `--ec-muted` para información secundaria. `--ec-blue` para enlaces y `--ec-gold` con tinta oscura para destacar una acción. No escribir en blanco sobre amarillo.
- Times en títulos; Instrument Sans local para texto, formularios y controles. Voseo, frases concretas y una decisión por paso. Explicar cuándo se sale a un organismo oficial. No pedir el DNI en una guía.
- `.ec-brand`, `.ec-button`, `.ec-link`, `.ec-title`, `.ec-note`. Mantener foco visible, controles de al menos 44 px, contraste AA, texto ampliable y una alternativa sin movimiento. Parar las animaciones con `prefers-reduced-motion`.
- Cada guía conserva su ilustración, su nombre y su acción principal. Usar `data-accent="blue"` en Empadronate y `data-accent="gold"` en Desregulación. Mantener el sello «Una guía de En Claro» como elemento secundario, sin imitar un encabezado gubernamental.

## Integración gradual

1. Copiar `dist/enclaro.css` y el fragmento `dist/network.html` a los recursos locales del sitio. En el fragmento, sustituir `href="#inicio"` por la URL HTTPS del índice **después** de verificar el dominio. Insertarlo fuera de formularios y conversaciones. Es un `details` nativo sin JavaScript. Conservar los enlaces absolutos a cada guía.
2. Mapear los nombres locales: `--paper:var(--ec-paper); --navy:var(--ec-ink); --ink:var(--ec-ink); --quiet:var(--ec-muted); --sent:var(--ec-blue); --gold:var(--ec-gold)`. Evitar duplicar la fuente cuando se integre en el compilador de la guía.
3. Migrar componentes de a uno y ejecutar las pruebas del sitio. En Empadronate editar la plantilla, no el resultado generado. En Desregulación empezar por `scripts/guide/guide.tmpl` y regenerar con su compilador. No reemplazar el flujo de preguntas ni los enlaces existentes. Verificar el acceso a fuentes y repositorio desde cada guía.

```html
<link rel="stylesheet" href="/assets/enclaro.css">
<div class="ec">
  <a class="ec-button" data-accent="blue" href="https://empadronate.com/">Votar desde el exterior</a>
  <p class="ec-note">Guía independiente. No es un sitio oficial.</p>
</div>
```
