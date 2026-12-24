# Instrucciones para Claude — sitio de CNGAZO (www.cngazo.com)

Dueño: Rolando Madrazo Martín, Director General de CNGAZO. Escríbele en español, claro y sin tecnicismos.

## Reglas al hacer cambios
1. El contenido está en `site/index.html` (español) y `site/en.html` (inglés). **Todo cambio de texto, imagen o video se hace en los dos archivos**, con la traducción al inglés correspondiente.
2. La página está dividida en vistas: cada `<section data-view="...">` es una sección (inicio, mru, gnc, gnl, repower, conversiones, hidrogeno, biogas, eneralt, fichas, contacto). Si agregas contenido, ponlo dentro de la sección correcta.
3. Enlaces internos: usa `href="#id"` (por ejemplo `#estacion-lcng`). `build.py` los convierte en la URL real de cada sección.
4. Imágenes nuevas: guárdalas en `site/img/` como `.webp` (máx. ~1600 px de ancho), con `width`, `height`, `alt` descriptivo y `loading="lazy"`. Usa rutas absolutas: `src="/img/nombre.webp"`.
5. Videos nuevos: `site/video/` en `.mp4` H.264 con `-movflags +faststart`, **menos de 25 MB** (límite de Cloudflare), `preload="none"` y póster en `site/img/`. Para que salgan en Google Videos, crea su página en `site/videos/` copiando una existente y agrégalo a `site/sitemap.xml` y a `site/videos/index.html`.
6. Una nueva sección del menú requiere: `data-view` nuevo, enlace en el menú (`data-nav`), el router (`TOP` en el script) y una entrada en `SECTIONS` de `build.py` con su título, H1 y descripción en español e inglés.
7. Antes de guardar, ejecuta `python3 build.py` y verifica que termine sin errores. No subas la carpeta `dist/` (se genera en Cloudflare).
8. Usa mensajes de commit claros en español, por ejemplo: `Agregar video de planta de Hubei en sección MRU`.

## SEO y GEO (no romper)
- Cada página conserva: un solo `<h1>`, `<title>` y `meta description` únicos, `canonical`, `hreflang` es-MX/en/x-default, Open Graph y datos estructurados JSON-LD (Organization, WebSite, WebPage, FAQPage en portada; WebPage, BreadcrumbList y Service en cada sección).
- Si cambias las preguntas frecuentes de la portada, actualiza también el bloque FAQPage del JSON-LD en ambos idiomas.
- `robots.txt` permite buscadores y asistentes de IA; `llms.txt` resume el sitio para asistentes de IA.
- Dominio oficial: `https://www.cngazo.com` (sin .mx). No usar cngazo.com.mx.

## Datos de contacto (no cambiar sin instrucción)
- Correo de formularios: contacto@gazo.com.mx
- WhatsApp: +52 55 1949 5778 (botón flotante y formularios)
- LinkedIn: https://www.linkedin.com/company/gazoconversiones/ · TikTok: https://www.tiktok.com/@cngazo.com.mx

## Contenido que el dueño pidió mantener
- CNGAZO es representante en México de Endurance Energy y de Biogasclean. LUXI solo aparece en GNC (skids).
- Eneralt (www.eneralt.mx) es aliado estratégico; su sección tiene logo y enlaces a eneralt.mx.
- No mostrar logotipos de otras empresas en fotos cuando exista alternativa (pidió quitar fotos con logos de terceros).
- No poner datos de propuestas comerciales (precios de equipos de Endurance) en el sitio.
