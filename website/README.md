# website

Static Vite site for this study. `build/project_data.py` checks results/primary-validation.json and writes data.json with 40 cases and map PNGs rendered from our own saved maps (no dataset images). `build/check_projection.py` checks the page data against the results. `tools/check_export.py <export.json> [data.json]` checks a case exported from the page.

From this folder: `npm ci`, `npm run build` (writes dist/), `npm run check`, `npm run preview` (binds 127.0.0.1). Set `SITE_BASE` to the hosted base path before building; the default is `./`.
