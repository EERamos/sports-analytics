# MLB — sub-proyecto del monorepo Sports Analytics

- **Código:** `mlb/src/` (un script por pieza, solo biblioteca estándar).
- **Datos:** Baseball Savant / Statcast; caché local en `mlb/cache/`
  (BIP-only 2026 en la serie de entropía), JSON publicados en `docs/data/`.
- **Páginas:** HTML plano en `docs/` con URLs estables (no se mueven al
  reorganizar); landing de la sección: `docs/seccion-mlb.html`.
- **Notebooks:** `notebooks/` (numerados por pieza) y borradores sin publicar
  en `content/drafts/`.
- **Límites:** entropía condicional a bola en juego (BIP); extras con ghost
  runner declarado.
