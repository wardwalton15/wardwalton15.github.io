# wardwalton15.github.io

Personal site, served by GitHub Pages from `main`. Plain HTML/CSS/JS, no build step.

## Layout

| Path | What it is |
|------|------------|
| `index.html`, `projects.html`, `writing.html`, `resume.html` | The four nav pages |
| `book-map.html` | Interactive SVG reading map. The old standalone URL redirects here. |
| `404.html` | Not-found page (uses root-absolute paths so it works at any URL depth) |
| `style.css` | All styles; design tokens live in `:root` |
| `data/projects.json` → `scripts/projects.js` | Project cards on `projects.html` |
| `data/writing.json` → `scripts/writing.js` | Essay cards on `writing.html` and the homepage |
| `_config.yml` | Keeps source/data files (`book_map.py`, the CSV, this README) off the public site |

When you change `style.css` or a script, bump its `?v=` query string in the HTML so browsers pick up the new file.

## Essays (automatic)

`.github/workflows/sync-substack.yml` runs daily (and on demand from the Actions tab). It reads the Substack RSS feed and adds any post published after the timestamp in `.github/substack-sync.json` to the top of `data/writing.json`, then commits.

- New entries get `"category": ""` and `"kind": "essay"`. Fill in a category, or switch `kind` to `"analysis"`, by editing the JSON.
- Existing entries are never touched, so hand edits are safe.
- To hide a post, delete its entry. It won't come back, because the sync only looks past `last_seen`.
- `"featured": true` pins a post to the homepage's three slots.
- Run locally: `python3 .github/scripts/sync_substack.py --dry-run`

## Projects (manual)

Add an object to `data/projects.json`: `title`, `description`, `link`, `type` (`internal`/`external`), `date` (`YYYY-MM-DD` or `null` with a `status`), `tags`, `category`, `tools`, and optionally `thumb`, `featured`, `links` (array of `{label, href}` for multi-link cards) and `source` (repo URL, shown on multi-link cards).

The homepage "Selected Work" section is hand-written in `index.html`.

## Reading map

Edit the country column in `ward_country_sheet - Sheet1.csv`, run `python3 book_map.py`, and commit the CSV, `data/books.json`, and `book-map.html`. Use the country names in `data/world.svg`. The SVG uses the previous [Folium world boundaries](https://github.com/python-visualization/folium/blob/main/examples/data/world-countries.json) projected with Equal Earth, plus a dot for Singapore. Small countries absent from the geometry need a new shape or marker.

### Country audit

The initial 199 rows have 198 mapped titles across 26 countries. Each book uses one association for its credited author. Existing associations were preserved where plausible, including authors with ties to several places. This is a consistency review of all rows with targeted biography checks.

- Grouped England, Scotland and Northern Ireland under United Kingdom. Expanded USA and corrected [Singapore](https://www.zurich.com/en/about-us/corporate-governance/kishore-mahbubani) and [Afghanistan](https://www.unhcr.org/khaled-hosseini). Standardized [Kohei Horikoshi](https://www.viz.com/my-hero-academia) across two volumes. DK Publishing remains unmapped as a corporate credit.
- [Ray Nayler](https://sf-encyclopedia.com/entry/nayler_ray) and [Vauhini Vara](https://sf-encyclopedia.com/entry/vara_vauhini) were both born in Canada and grew up in the US. Their existing assignments differ (Canada and US respectively). Consider these together if adopting a strict birthplace rule.
- [Omar El Akkad](https://www.pacificu.edu/about/directory/people/omar-el-akkad) retains Egypt despite later ties to Canada and the US. [Kaveh Akbar](https://www.islam.museum/en/person/kaveh-akbar/) retains Iran and Khaled Hosseini retains Afghanistan. Both also have American ties.
- [Benjamín Labatut](https://pushkinpress.com/our-authors/benjamin-labatut/) retains Chile despite being born in the Netherlands. [Albert Camus](https://iep.utm.edu/albert-camus/) retains France despite birth in colonial Algeria.
- Czechia represents [Franz Kafka’s Prague](https://kafkamuseum.cz/en/biography) and the Czech side of [Milan Kundera’s Czech and French career](https://kultura.brno.cz/documents/12175616/12697282/OK%20Katalog%20Kundera%20ENG_A_144dpi.pdf/7a0d00b8-7a0e-8fbe-58a6-620d4bb125c3#page=6).
