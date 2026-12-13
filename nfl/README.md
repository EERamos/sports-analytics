# NFL — sub-proyecto del monorepo Sports Analytics

- **Código:** `nfl/src/` (un script por pieza, solo biblioteca estándar).
- **Datos:** nflverse play_by_play (CC-BY 4.0); caché local en `nfl/cache/`,
  JSON publicados en `docs/data/`.
- **Páginas:** HTML plano en `docs/` con URLs estables (no se mueven al
  reorganizar); landing de la sección: `docs/seccion-nfl.html`.
- **Notebooks:** `notebooks/` (numerados por pieza) y borradores sin publicar
  en `content/drafts/`.
- **Límites:** nflverse no trae hang time; la caída del despeje es proxy
  declarado. Internacional = proxy de estadio neutral (pieza 314).
