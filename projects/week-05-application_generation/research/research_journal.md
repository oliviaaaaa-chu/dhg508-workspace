# Research Journal

- [Design Document](../design/design_doc.md)

## 2026-10-07 (night, cluster)

- Added Leaflet.markercluster to the map after the user reported
  overlapping pins in dense cities (Jerusalem, Lhasa — where the Jokhang
  647 CE and the Potala 1645 CE share one screenful). Zoomed out:
  numbered bubbles per area ("37"); zoom in: the bubbles split into
  single pins; from zoom 12 every pin stands alone
  (disableClusteringAtZoom). Graceful fallback to a plain layer group if
  the plugin fails to load. The map note explains the behaviour in both
  languages. Also fixed a case bug found by the user's testing: religion
  chips with capitalised keys ("Christianity") matched nothing because
  the filter compared them against lowercased religion text — both map
  and catalog filters now lowercase both sides.

## 2026-10-07 (night, after removal)

### World map added: religion + 100-year-era filters

- User request: a map showing where all the buildings are, filterable by
  religion and by building era with 100-year buckets.
- Build step 4 (`scripts/04_map_coordinates.py`): three new columns
  (lat, lng, year) on all 217 rows. year = primary construction year of
  the standing fabric, negative = BCE (Göbekli Tepe -9500 .. Cardboard
  Cathedral 2013). Coordinates AI-assigned from each site's documented
  location (Britannica/UNESCO/official pages); approximate for large
  complexes (pin = principal structure); flagged as AI-assigned data in
  the catalog provenance, which now prints a YEAR/MAP line per block.
- Frontend: Leaflet 1.9.4 + OpenStreetMap tiles from the CDN (internet
  needed for the map only). The map section hides behind a "World map"
  button next to the catalog button; religion chips (shared set with the
  catalog) and an era dropdown built from the data (100-year buckets,
  BCE ranges labelled e.g. 9401–9500 BCE). Markers are circle pins
  coloured by religion; popups show photo (where present), name, id,
  religion, chronology and place, in the selected language. Map init is
  lazy with invalidateSize on reveal; an offline fallback message shows
  if Leaflet fails to load.
- Tested: /api/buildings carries lat/lng/year (217/217 set); inline JS
  passes node --check; server runs clean.

## 2026-10-07 (night, later)

### Photo-identification section removed at the user's request; live model verified

- The user asked to delete the photo-search section. The identify panel
  and its JS were removed from `static/index.html`, and the
  `/api/identify` endpoint plus the photo-hash machinery from
  `server.py`. `scripts/03_photo_descriptions.py` remains as a build
  step: the `photo_desc` / `photo_desc_zh` fields it added stay in the
  database and feed the description-based retrieval. The audit log
  (`identification_log.jsonl`) records the identifications made while
  the feature was live.
- First successful live DeepSeek verification from this machine (the key
  became available at user level): "Which sacred buildings are in
  Jerusalem?" -> 6 rows, cited answer; 金廟在哪裏？ -> 3 rows
  ([BLD-013], [BLD-174], [BLD-173]) and a Traditional-Chinese answer
  that distinguishes all three "Golden Temples" (Amritsar, Varanasi,
  Dambulla) and states the counting rule — the rubric working as
  designed, in both languages.

## 2026-10-07 (night)

### Photo-only identification: hash matching + photo descriptions in the DB

- The user asked for identification from a photo alone, no description.
  DeepSeek's chat API is text-only, so this is done without the model:
  the ten week-03 photographs are fingerprinted at server start-up with
  a 64-bit dHash (Pillow, grayscale 9x8); an uploaded photo whose hash is
  within 12 bits of a stored one is identified deterministically, with
  the distance and citations shown. Requires Pillow (already installed,
  v12.3). Images are never stored; the audit log gained a match_type.
- Third build step: `scripts/03_photo_descriptions.py` stores a visual
  description of each of the ten photographs (EN + Traditional Chinese,
  photo_desc / photo_desc_zh), written by the AI after reading the
  actual image files — viewpoint, lighting, what is in frame. Flagged as
  AI visual descriptions in the catalog provenance, not as sources.
- Test results: re-encoded and downscaled copies of bld_009.jpg match at
  distance 0; the ten stored photos sit 20-40 bits apart (no false
  positives at threshold 12); a non-matching upload falls through to the
  description path (BLD-189/014 for "temple on a hill in the forest,
  cambodia" — fuzzy retrieval, model + visitor decide). One real bug
  caught by testing: match_photo returned (row, dist) but the caller
  unpacked (bid, dist) and crashed on dict key lookup — fixed.
- Limitation stated plainly in the UI: photo-only matching covers the
  ten photographed buildings; the other 207 need the description path.

## 2026-10-07 (evening)

### Home page redesigned around two tasks: ask, and identify from a photo

- The user wanted the home page simplified: no full gallery on load; two
  sections — ask-a-question, and upload-a-photo identification. The
  catalog moved behind a "Browse all 217 buildings" toggle.
- The identification section is a rigorous version of the week-03
  exercise: DeepSeek's chat API is text-only, so the model genuinely
  cannot see the uploaded photo. The page says so. The server matches
  the visitor's description against the database (the same retrieval as
  /api/ask), shows the top candidates as cards with the database's own
  photographs, and the model gives a cited verdict over only those rows
  (`IDENTIFY_RULES`: no row no sentence; "no confident match" allowed;
  never guess from model memory). The visitor confirms visually — the
  database answers, the model reasons, the human decides.
- New endpoint POST /api/identify: accepts a base64 data URL (jpeg/png,
  max 15 MB, magic-byte checked), returns candidates + verdict; when the
  model is unreachable it still returns the candidates so the visitor
  can compare them by eye. Images are never stored; each request is
  logged to identification_log.jsonl (sha256, size, description,
  candidate ids) as an audit trail.
- Tested without the key: description "a golden temple in the middle of
  a pool, Amritsar" retrieves both Harmandir Sahib (BLD-013) and Dambulla
  (BLD-173, literally named "Golden Temple of Dambulla") — a nice
  demonstration that retrieval is fuzzy, the model reasons over rows,
  and the visitor's eyes decide. Bad image data -> 400.

## 2026-10-07 (later same day)

### Database expanded to 217 buildings for the sacred-buildings app

- User asked for "at least 200" sacred buildings. The bulk expansion
  (197 entries, BLD-029..BLD-225) was drafted by the AI in five data
  modules (Western Christianity 48; world Christianity + Judaism 35;
  Islam 35; Buddhism + Hinduism 40; Jain, Sikh, Shinto, Chinese
  traditions, Bahai, Zoroastrian, ancient, modern 39) and inserted by
  `scripts/02_expand_to_200.py`, which validates (unique ids, non-empty
  fields, no duplicate names) before writing and aborts unchanged on any
  error. Final count: 217 buildings, all with EN + Traditional Chinese
  fields, religion tags and per-field (standardized) sources.
- Coverage balance across traditions and regions was deliberate
  (Catholic 44, Islam 32, Buddhism 25, Hinduism 15, Anglican 9, Judaism
  8, Shinto 7, plus Orthodox, Lutheran, Jain, Sikh, Bahai, Zoroastrian,
  Confucian/Taoist/folk, and ancient traditions from Göbekli Tepe to the
  Rapa Nui ahu).
- Provenance honesty: the bulk layer's per-field sources are standardized
  from each entry's INFO SOURCES authorities (dates/facts/places "as
  documented in" Britannica / UNESCO / official sites); the catalog
  states plainly that these are AI-drafted, pending the user's
  entry-by-entry review. Text-only entries remain photograph-free; the
  gallery shows placeholder cards.
- App scaled up for 217 rows: the ask endpoint now sends at most 12
  retrieval rows, falling back to a capped 40-row sample plus the
  server-computed stats when nothing scores; the rules text derives the
  id range from the database (BLD-009..BLD-225); the gallery gained
  religion chips for the new traditions.
- Retrieval smoke tests: "Which sacred buildings are in Jerusalem?" ->
  the three week-03 Jerusalem rows plus matching bulk rows; "What did Le
  Corbusier build that is sacred?" -> Ronchamp only; "Which building has
  a spiral minaret?" -> Samarra only; 金廟在哪裏？ -> BLD-013 first;
  "What is the tallest church in the world?" -> Ulm Minster first;
  "Where did Guru Gobind Singh found the Khalsa?" -> Anandpur Sahib
  first. DeepSeek live calls still to be run by the user in the terminal
  where `DEEPSEEK_API_KEY` is set.

## 2026-10-07

### Sacred-buildings database expanded and given its own app (week 03 + week 05 combined)

- The week-03 database (10 buildings, English only, user-attached
  photographs) was expanded to 20 buildings for the new app. Work done in
  `sacred-buildings-app/` inside this week-05 project; the week-03 originals
  are untouched (the expanded sqlite is a copy).
- Six columns added to the `buildings` table: `religion`, `religion_zh`,
  `building_zh`, `date_zh`, `fact_zh`, `names_places_zh`. For the original
  10, these are AI translations / classifications of the existing English
  rows — no new factual claims; flagged as such in the catalog provenance.
- Ten new text-only entries BLD-019..028 (Angkor Wat, Temple of Heaven,
  Ise Grand Shrine, Brihadisvara, Chartres, Blue Mosque, Masjid al-Haram,
  Shwedagon, St Basil's, Sagrada Família), drafted by the AI from cited
  authorities (Britannica / UNESCO / official sites), approved by the user
  before insertion. They have no photograph: `image_file` is NULL and the
  `source` field says so. Per-field sources follow the week-03 pattern;
  the catalog was regenerated with a full provenance section.
- New app `sacred-buildings-app/` (`server.py` + `static/index.html`,
  stdlib only): a gallery of all 20 buildings (search + religion filter
  chips, EN/繁中 toggle, week-03 photos served by relative path, placeholder
  cards for text-only entries) plus the ask-the-database box. Same
  grounding contract as the emperors app: retrieval picks the rows, the
  model may use only those rows, every claim carries [id: source], "the
  data has no answer" otherwise.
- Retrieval notes: word matching with a stopword list (the/sacred/built
  were poisoning the ranking), names ranked above facts, CJK substring
  matching against the zh fields (whole-run matching failed on 金廟在哪裏 —
  no spaces), year matching against each building's chronology. Fallback:
  if nothing scores, the model gets all 20 rows.
- Tested without the key (retrieval + all endpoints; the /api/ask 502 path)
  and with a small import harness: 金廟在哪裏？ -> [BLD-013]; "Which sacred
  buildings are in Jerusalem?" -> [BLD-011, BLD-012, BLD-017]; "What was
  built under Suryavarman II?" -> [BLD-019]. Live DeepSeek calls to be
  run by the user in the terminal where `DEEPSEEK_API_KEY` is set.

## 2026-10-06

### DeepSeek key registered, ask-the-database app built (Week 5, challenges 3-4)

- Challenge 3: DeepSeek API key created at platform.deepseek.com and stored
  as the `DEEPSEEK_API_KEY` environment variable (user level) — never in a
  file that goes into Git. Verified with a minimal live call.
- Challenge 4: new app at `code/app/` — `server.py` (stdlib only) +
  `static/index.html`. The page takes a question in English or Traditional
  Chinese; the server retrieves matching rows from the three trad CSV
  exports (name/title/year/era matching, then each hit ruler's dynasty,
  eras, predecessor and successors), and calls the real deepseek-chat API
  with the rubric rules and ONLY those rows. The answer comes back cited
  [id: source], with the exact rows shown on the page for checking.
- Where the demo had its fixture (saved model-response.json returned for
  every photo), this app makes the real API call (`ask_deepseek()`).
- Live tests: "Who ruled in 1127?" -> 15 rows, four rulers by state, all
  cited; "Who followed 嬴政?" -> 3 rows, 胡亥 cited [2: Shiji, juan 6].
  Also observed the rubric working under failure: a test with broken
  character encoding produced zero rows and the model answered "the data
  has no answer" instead of filling in from its own knowledge.
- `code/test_skill.py` still passes (44/280/35, all patterns run).

### Skill reorganised into an index and three documents (Week 5, challenge 1)

- Restructured the skill per the Week 5 instructions: `SKILL.md` is now a
  short index that routes by job — answering → `skills/what-it-does.md`,
  extending the database → `skills/how-to-maintain.md`, the rules that
  always hold → `skills/principles.md`.
- `what-it-does.md` folds in the old `skills/tables.md` (schema) and
  `skills/queries.md` (Python-on-CSV patterns) plus the answering workflow;
  `how-to-maintain.md` is the old `skills/adding-data.md`; `principles.md`
  merges the old `skills/conventions.md` with the rubric rules 0-4 that
  used to sit inside `SKILL.md`.
- Old four files deleted — their content lives in the new three; no
  duplicates. `code/test_skill.py` updated to check the new filenames.
- Substantive content unchanged; only routing, cross-references and one
  counting fix (five, not four, states romanise as "Han").

## 2026-09-29

### Live test failed — rubric embedded into SKILL.md (improvement-log entry 6)

- The user's cold run of the skill answered from general knowledge — the
  rubric's automatic-fail case. Root cause: SKILL.md said what to do but
  not what NOT to do with the model's own historical knowledge.
- Fix: rubric criteria (grounded / cited / honest limits / right question)
  now live inside SKILL.md as enforced rules 0-4, with the hard gate first
  and the explicit negative: general knowledge is exactly what must not
  appear; no row, no sentence; uncited = invented.
- Re-test after: 「武則天是唯一的女皇帝嗎」now answers scoped to the data's
  range with [140] cited instead of a bare general-knowledge "yes".
- improvement-log.md entry 6 records trigger/wrong/changed/after.

### Skill switched to the traditional-Chinese CSVs

- `SKILL.md` rewritten: the only data source is now the three
  traditional-Chinese CSV exports (`*_trad.csv`, read with Python's csv
  module); the simplified exports and the SQLite file are for the build
  pipeline only, never for answering.
- New language rule: answers in English; Traditional Chinese for personal
  names, titles, era names, state names and quotes — and full Traditional
  Chinese when the user writes in Chinese.
- Supporting files made consistent: `skills/queries.md` rewritten as
  Python-on-CSV patterns; `skills/tables.md` and `skills/conventions.md`
  now use traditional characters (劉裕， 萬曆， 朱祁鎮…); `skills/adding-data.md`
  marks the re-export step as mandatory (a stale CSV = outdated answers).
- `code/test_skill.py` rewritten to verify the skill's own claims: the three
  trad CSVs load (44/280/35), every documented query pattern runs, and era
  21 comes back as 萬曆 in traditional characters.

### Improvement log written (challenge 5)

- `improvement-log.md` (project root): 5 entries — mojibake (trigger: a
  Chinese query returning None), missing Tang→Later Liang link (trigger:
  "who followed Li Zhu" → empty), 杨侗's death year (trigger: consistency
  sweep), the restored-emperor chain rebuilt twice (trigger: era +
  predecessor checks), and the duplicate-name build failure.
- Pattern noted in the log: three of five errors were invisible at insert
  time; only the build→check→export routine catches them. Future entries
  must start with a trigger from that routine.
- Challenge 5 done with 5 entries (3 required).

### Rubric and test run (challenge 4)

- `research/notes/rubric.md`: four criteria (grounded / cited / honest
  limits / right question), 0-2 each, hard gate — inventing anything caps
  the score at fail.
- `research/notes/test-questions.md`: 12 questions covering all six
  required types, each answered through the skill and scored: 12/12 pass
  (8/8).
- Every answer's claims were verified against live queries
  (`code/run_test_queries.py` runs the exact queries behind each answer).
- Honest caveat recorded in the file: answers were produced alongside the
  skill that governs them — the sheet must be re-run cold through the live
  agent in the demo; any failure goes to improvement-log.md (challenge 5).

### Progressive skill written (challenge 3)

- `SKILL.md` (project root): short entry point — what the database is, when
  to use it, the citation rule (`[id]` + source), the no-answer rule, and
  hand-over to the second skill.
- Detail files, read only when needed:
  - `skills/tables.md` — every table and column, with the special rows
  - `skills/queries.md` — copy-paste SQL for the usual questions
  - `skills/conventions.md` — rules for dates (negative BCE, no year 0) and
    names (collisions, title vs name), plus the counting rules
- Second skill: `skills/adding-data.md` — the add-new-material skill
  SKILL.md hands over to; encodes the repeatable steps (new seed file,
  rebuild, checks, re-export, journal entry).
- Verified with `code/test_skill.py`: all referenced files exist; all
  documented queries run against the rebuilt database unmodified.

### Spot-check done (challenge 2)

- Sampled 20 random rows (seed 20260929, reproducible) →
  `research/notes/spot-check-20-sample.csv`; audited each against the cited
  standard histories. **20/20 passed.**
- The full-database sweep (`code/checks.py`, all 359 rows) is what found the
  real errors: 9 data errors (2 wrong death years — 杨侗 621→619, 图帖睦尔
  1329→1332; 3 two-reign rows whose years didn't cover the restoration —
  李显， 李旦， 朱祁镇； 4 wrong predecessor links through the 690-712 and
  1457-1464 handovers — 武曌， 李重茂， 李隆基， 朱见深) and 2 check-rule
  fixes (predecessor adjacency rewritten for two-reign rows; documented
  exceptions whitelisted).
- All fixes applied in seeds, rebuilt (still 359 rows), CSVs regenerated
  (simplified + traditional). Checks now clean.
- Full log: `research/notes/spot-check-20-log.md`.
- Demo point earned the hard way: the random sample caught nothing; the
  systematic checks caught everything.

### Error found and fixed: UTF-8 mangled by shell round-trip

- **The error:** editing `seed_12` and `seed_13` with PowerShell
  `Get-Content -Raw` / `Set-Content` read the UTF-8 files in the ANSI
  codepage and wrote the mojibake back as UTF-8 — every Chinese character in
  both files was corrupted (e.g. 赵匡胤 → èµµåŒ¡èƒ¤).
- **How it was caught:** the verify script's Chinese-string queries returned
  nothing, and row 204 printed garbage in the console.
- **The fix:** both seed files rewritten from scratch with the editor tool;
  rebuilt and re-verified. A dedicated `code/check_encoding.py` now scans
  every text column for mojibake patterns — result: 0 bad cells.
- **Rule going forward:** never round-trip UTF-8 files through shell string
  operations on this machine; edit UTF-8 files only in the editor, or use
  `Get-Content -Encoding UTF8` if a script must read them.

### Zhu Wen predecessor link

- Zhu Wen (id 141, Later Liang) had predecessor_id NULL; set to 139 (Li Zhu,
  last Tang) per design rule 4 — the Tang→Later Liang abdication link now
  resolves: "who followed Li Zhu" → 朱温, Later Liang.

### Database completed (first full pass)

- Seeds 4-13 written: Xin (Wang Mang) → Eastern Han (with Gengshi, the
  Marquess of Beixiang and Shaodi Liu Bian as flagged claimants) → Three
  Kingdoms → both Jins → Northern dynasties (incl. child-emperor Yuan Zhao and
  the two rival puppets of 531-32) → Southern dynasties → Sui (incl. rival
  claimant Yang Tong) → Tang (two-reign rows for Zhongzong and Ruizong) → Wu
  Zhou (Wu Zetian) → Five Dynasties → Ten Kingdoms (kings flagged) → Liao,
  Song, Xi Xia, Jin → Yuan (incl. the erased Tianshundi) → Ming (two-reign
  Yingzong row) → Qing (Nurhaci included from Later Jin founding, per rule 3).
- Seed 14: era names — complete for Ming/Qing, iconic selections for Han,
  Tang, Song.
- Final counts: **44 dynasties, 280 rulers, 35 era names = 359 rows**.
- `PRAGMA foreign_key_check` clean. 21 cross-dynasty predecessor links are
  intentional (the abdication-coup chain, e.g. Cao Pi → Han Xiandi); design
  doc rule 4 rewritten to state this.
- Known name-collision traps recorded in notes: three Liu Yu (刘裕/刘彧/刘昱),
  two Sima Yan (司马炎/司马衍), two Zhao Xu (赵顼/赵煦), Li Heng twice
  (李亨/李恒), Xuanzong 玄宗/宣宗, Huizong 宋徽宗/元惠宗.
- Several posthumous-name fields carry explicit "(to verify)" flags — these
  are the material for the 20-row spot-check (challenge 2) before the demo.
- Next: spot-check 20 random rows against ctext.org originals; write the
  progressive skill, rubric and test questions (challenges 3-4).

### Setup (earlier today)

- Copied `templates/project_template` to `projects/chinese_emperors/`.
- Wrote design doc: scope 221 BCE–1912 CE, counting rules (who is a ruler,
  who is excluded), date convention (negative = BCE, no year 0).
- Wrote `code/schema.sql`: 3 tables (`dynasties`, `rulers`, `era_names`),
  3 foreign keys (`rulers.dynasty_id`, self-referencing
  `rulers.predecessor_id`, `era_names.ruler_id`), indexes on all FK columns.
- Seed batch 1: 44 dynasties/states with years, capitals, sources, notes.
- Seed batch 2: Qin — Ying Zheng, Huhai, Ziying (Ziying kept but flagged as
  king, not huangdi).
- Seed batch 3: Western Han (16 ruler rows incl. deposed Liu He and
  never-emperor Ruzi Ying) + Wudi's first 3 era names as the worked example
  of the third table.
- Built `code/build_db.py`: rebuilds `artifacts/chinese_emperors.db` fresh
  with `PRAGMA foreign_keys = ON`; adding material = new seed file + rerun.
- Fixed two build errors: duplicate dynasty name `Wu` (Three Kingdoms vs
  Ten Kingdoms state) → renamed the latter `Yang Wu`; console encoding
  (cp1252) → stdout forced to UTF-8 in build script.
- Verified: `PRAGMA foreign_key_check` clean; 44 dynasties, 16 rulers,
  3 era names.
- Next: Eastern Han onward, one seed file per dynasty, then spot-check
  20 rows (challenge 2), then progressive skill + rubric (challenges 3-4).
