# App: browse and ask the sacred buildings database

A page anyone can open in a browser, backed by a small Python server that
asks the **real** DeepSeek model and reads the expanded Week 3
sacred-buildings database (217 buildings, BLD-009..BLD-225).

The home page has the ask panel, with the catalog behind a button:

- **Ask the database** — type a question in plain language (English or
  Traditional Chinese); the server retrieves the rows that could answer
  it, gives only those rows to the model together with the answering
  rules, and returns a cited answer plus the exact rows the model saw.
  Verified live: 金廟在哪裏？ returns a Traditional-Chinese answer
  distinguishing all three "Golden Temples" (Amritsar, Varanasi,
  Dambulla) with per-row citations.
- A button reveals the **full catalog** (search + religion filters) for
  browsing all 217 buildings.
- A button opens the **world map** (Leaflet + OpenStreetMap tiles from the
  CDN): one pin per building, coloured by religion, popups with photo,
  chronology, place and fact. The map filters by **religion** (the same
  chips as the catalog) and by **construction era in 100-year buckets**
  (a dropdown from Göbekli Tepe's 9401–9500 BCE to the 2000s). The map
  tiles need an internet connection.

A photo-identification panel (upload a photo; deterministic hash matching
against the ten stored photographs + description-based matching) was
built and then removed at the user's request; its build step
(`scripts/03_photo_descriptions.py`) remains, because the `photo_desc`
fields it added to the database still feed the text retrieval.

```sh
python sacred-buildings-app/server.py            # open http://localhost:8000
PORT=8765 python sacred-buildings-app/server.py  # if 8000 is already in use
```

Python standard library only; the map loads Leaflet and map tiles from
the CDN (internet needed for the map only). The API key comes from the
`DEEPSEEK_API_KEY` environment variable — keep it out of Git.

| File | What it does |
|---|---|
| `static/index.html` | the page: EN/繁中 toggle, ask panel, collapsible catalog with search + religion filters, world map with religion + era (100-year) filters |
| `server.py` | loads the sqlite database, serves the catalog at `GET /api/buildings` and the week-03 photos at `GET /images/<file>`, retrieves matching rows, calls DeepSeek at `POST /api/ask` (cited Q&A) |
| `sacred-buildings.sqlite` | the expanded database — copy of `../../week-03-sacred-buildings/sacred-buildings.sqlite` with eleven added columns |
| `sacred-buildings-catalog.txt` | regenerated human-readable catalog, including the new entries and full provenance |
| `scripts/01_expand_database.py` | reproducible build step 1: copies the week-03 DB, adds the columns, backfills the original 10, inserts the first 10 text-only entries |
| `scripts/02_expand_to_200.py` | reproducible build step 2: validates and inserts the 197 bulk text-only entries (BLD-029..BLD-225), regenerates the catalog |
| `scripts/03_photo_descriptions.py` | build step 3: visual descriptions (EN/zh) of the ten week-03 photographs, written from the actual image files |
| `scripts/04_map_coordinates.py` | build step 4: world-map coordinates (lat/lng) and canonical construction year (negative = BCE) for all 217 buildings |
| `scripts/entries_02_a.py` .. `entries_02_e.py` | the bulk entries as data modules (Western Christianity; world Christianity + Judaism; Islam; Buddhism + Hinduism; Jain, Sikh, Shinto, Chinese traditions, Bahai, Zoroastrian, ancient, modern) |

## What changed in the database

Eleven columns added to the `buildings` table: `religion`, `religion_zh`,
`building_zh`, `date_zh`, `fact_zh`, `names_places_zh` (build steps 1-2);
`photo_desc`, `photo_desc_zh` (build step 3 — visual descriptions of
the ten week-03 photographs, written by the AI from the actual image
files); `lat`, `lng`, `year` (build step 4 — AI-assigned world-map
coordinates and the primary construction year of the standing fabric,
negative = BCE). For the original
10 entries these are AI translations / classifications of the existing
English rows (no new factual claims). For all new entries (BLD-019
onward) they are new content, drafted from the authorities cited per
field (Britannica, UNESCO, official sites); their `source` field records
that they have no photograph. The bulk layer (BLD-029..) standardises
per-field sourcing from each entry's INFO SOURCES line and is pending
the user's detailed review, entry by entry.

The retrieval: English words (stopwords removed, names ranked above
facts), CJK substrings against the zh fields, and year matching against
the chronology. The top 12 scoring rows go to the model; if nothing
scores, a capped sample of the database goes with the server-computed
stats, so counting questions still have an honest ground.
