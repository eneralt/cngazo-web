# CNGAZO · www.cngazo.com

Sitio web de CNGAZO, S.A. de C.V. (GNC, GNL, MRU, hidrógeno, biogás, conversiones y Eneralt), en español e inglés.

## Cómo está organizado

| Carpeta / archivo | Qué es |
|---|---|
| `site/index.html` | Página completa en **español** (todas las secciones) |
| `site/en.html` | Página completa en **inglés** (mismas secciones) |
| `site/img/`, `site/video/` | Imágenes (`.webp`) y videos (`.mp4`, máx. 25 MB cada uno) |
| `site/videos/` | Una página por video, para Google Videos |
| `site/sitemap.xml` | Sitemap base (portada y videos); las secciones se agregan solas |
| `build.py` | Genera `dist/`: una página propia por sección (`/gnl/`, `/en/lng/`…), sitemap y llms.txt |
| `wrangler.jsonc` | Configuración de Cloudflare (publica la carpeta `dist/`) |

## Publicación automática

Cada cambio que se guarda en la rama `main` se publica solo en Cloudflare:

- Build command: `python3 build.py`
- Deploy command: `npx wrangler deploy`

## Probar en su computadora (opcional)

```
python3 build.py
python3 -m http.server --directory dist 8000
```
