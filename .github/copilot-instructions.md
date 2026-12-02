# Copilot Instructions for wardwalton15.github.io

Static personal site (plain HTML/CSS/JS, no build step) served by GitHub Pages. See `README.md` for file layout and how essays and projects are added.

## Design system

Editorial "ink and paper" look. Use the tokens in `style.css` `:root` rather than raw values.

- Colors: `--ink #1a1410`, `--paper #f0ebe0`, `--cream #faf6ed`, `--sienna #8B4513`, `--gold #c9a84c`, `--accent-ink`, `--slate`, `--muted`
- Fonts: Playfair Display (`--font-display`, headings), IBM Plex Mono (`--font-mono`, UI and labels), Libre Baskerville (`--font-serif`, prose)
- Reusable pieces: `.rule` (gradient hr), `.label` (small uppercase mono), `.stat-row` / `.stat-key` / `.stat-value`, `.pill`, `.btn-primary` / `.btn-secondary`, `.fade-in` with `--delay-N`
- Spacing and type scales: `--sp-*` and `--text-*`

## Conventions

- Every page shares the same header (knight SVG mark plus nav: About, Projects, Writing, Résumé) and the same `.site-footer`. Change them in all pages together, including `404.html`, which uses root-absolute paths.
- Dynamic grids fetch JSON from `data/` and render with template strings. Escape user-facing strings (see `escapeHtml` in `scripts/writing.js`).
- `data/writing.json` is appended to automatically by `.github/workflows/sync-substack.yml`. Don't reformat it.
- Bump the `?v=` cache-busting query string when changing `style.css` or a script.
- Respect `prefers-reduced-motion`; animations live inside that media query.
- No frameworks or bundlers.
