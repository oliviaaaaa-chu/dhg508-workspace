# -*- coding: utf-8 -*-
"""02_expand_to_200.py -- insert the bulk entries (BLD-029 onward) into the
expanded sacred-buildings database and regenerate the catalog.

Run AFTER scripts/01_expand_database.py:

    python scripts/02_expand_to_200.py   (from the sacred-buildings-app folder)

The entries live in five data modules (entries_02_a .. entries_02_e). Every
one is a text-only record: no photograph, drafted from the cited
authorities, approved for bulk insertion by the user. Per-field sources are
standardized from each entry's info_sources (an entry may override them).

The script validates (unique ids, non-empty required fields, no duplicate
names) before inserting anything, and aborts without changes on any error.
"""

import importlib
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

DB = HERE.parent / "sacred-buildings.sqlite"
CATALOG = HERE.parent / "sacred-buildings-catalog.txt"
COMPILED = "2026-10-07"

FIRST_ID_NUMBER = 29

MODULES = ["entries_02_a", "entries_02_b", "entries_02_c",
           "entries_02_d", "entries_02_e"]

REQUIRED = ("building", "date", "fact", "names_places", "info_sources",
            "religion", "religion_zh", "building_zh", "date_zh", "fact_zh",
            "names_places_zh")

WEEK03_CATALOG = HERE.parents[2] / "week-03-sacred-buildings" / \
    "sacred-buildings-catalog.txt"


def validate(entries, existing_names):
    errors = []
    seen_names = set(existing_names)
    for i, e in enumerate(entries):
        n = FIRST_ID_NUMBER + i
        eid = f"BLD-{n:03d}"
        if n > 999:
            errors.append(f"{eid}: id number out of range")
        for field in REQUIRED:
            if not e.get(field):
                errors.append(f"{eid}: missing field {field}")
        name = e["building"].strip().lower()
        if name in seen_names:
            errors.append(f"{eid}: duplicate building name {e['building']!r}")
        seen_names.add(name)
    return errors


def insert(entries):
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM buildings")
    before = cur.fetchone()[0]

    cols = ("id building date fact names_places source image_file "
            "info_sources date_source fact_source names_places_source "
            "religion religion_zh building_zh date_zh fact_zh "
            "names_places_zh").split()
    marks = ", ".join("?" * len(cols))
    text_only = ("Text-only entry: no photograph attached; drafted "
                 f"{COMPILED} by the AI assistant (GLM, via opencode) from "
                 "the authorities listed in the info sources; bulk-inserted "
                 "as approved by the user.")
    rows = []
    for i, e in enumerate(entries):
        eid = f"BLD-{FIRST_ID_NUMBER + i:03d}"
        rows.append((eid, e["building"], e["date"], e["fact"],
                     e["names_places"], text_only, None, e["info_sources"],
                     e.get("date_source") or
                     f"Chronology as documented in: {e['info_sources']}",
                     e.get("fact_source") or
                     f"Description as documented in: {e['info_sources']}",
                     e.get("names_places_source") or
                     f"Location, patronage and administration as documented "
                     f"in: {e['info_sources']}",
                     e["religion"], e["religion_zh"], e["building_zh"],
                     e["date_zh"], e["fact_zh"], e["names_places_zh"]))
    cur.executemany(
        f"INSERT INTO buildings ({', '.join(cols)}) VALUES ({marks})", rows)
    con.commit()
    cur.execute("SELECT COUNT(*) FROM buildings")
    after = cur.fetchone()[0]
    con.close()
    return before, after


def write_catalog(first_mod):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute("SELECT * FROM buildings ORDER BY id")
    rows = cur.fetchall()
    con.close()

    out = []
    out.append("WEEK 03 - SACRED BUILDINGS CATALOG (DHG508 Critical Digital History)")
    out.append("expanded edition for the week-05 sacred-buildings app")
    out.append("=" * 78)
    out.append(f"Total buildings: {len(rows)} (BLD-009..018 original "
               "photographs, BLD-019..028 approved text-only, BLD-029.. bulk "
               f"text-only) | Sources: demo-buildings CSVs, week-03, plus "
               f"AI-drafted expansions compiled {COMPILED}")
    out.append("")
    out.append("-" * 78)
    for r in rows:
        out.append(f"ID:            {r['id']}")
        out.append(f"BUILDING:      {r['building']}")
        out.append(f"BUILDING (zh): {r['building_zh']}")
        out.append(f"DATE:          {r['date']}")
        out.append(f"DATE (zh):     {r['date_zh']}")
        out.append(f"FACT:          {r['fact']}")
        out.append(f"FACT (zh):     {r['fact_zh']}")
        out.append(f"NAMES/PLACES:  {r['names_places']}")
        out.append(f"NAMES (zh):    {r['names_places_zh']}")
        out.append(f"RELIGION:      {r['religion']}")
        out.append(f"RELIGION (zh): {r['religion_zh']}")
        out.append(f"SOURCE:        {r['source']}")
        out.append(f"INFO SOURCES:  {r['info_sources']}")
        out.append(f"IMAGE:         {r['image_file'] or '(none - text-only entry)'}")
        if r["photo_desc"]:
            out.append(f"PHOTO:         {r['photo_desc']}")
            out.append(f"PHOTO (zh):    {r['photo_desc_zh']}")
        year = r["year"] if r["year"] is not None else "?"
        out.append(f"YEAR:          {year} (negative = BCE)")
        out.append(f"MAP:           {r['lat']}, {r['lng']}")
        out.append("-" * 78)

    # provenance: original week-03 per-field sources, then 01's approved
    # entries, then a note for the bulk entries.
    original = WEEK03_CATALOG.read_text(encoding="utf-8", errors="replace")
    marker = "PER-FIELD SOURCES OF INFORMATION"
    tail = original[original.index(marker):] if marker in original else ""

    out.append("")
    out.append("=" * 78)
    out.append("=" * 78)
    out.append("PROVENANCE / SOURCES OF INFORMATION")
    out.append("")
    out.append(f"Expanded {COMPILED} by the AI assistant (GLM, via opencode). "
               "The Traditional Chinese fields (building_zh, date_zh, "
               "fact_zh, names_places_zh) and the religion tags (religion, "
               "religion_zh) for ALL entries are AI translations / "
               "classifications of the English rows, made for the bilingual "
               "app; they add no new factual claims and are not independent "
               "sources.")
    out.append("")
    out.append("PHOTO DESCRIPTIONS (photo_desc, photo_desc_zh) for the ten "
               "week-03 entries were written by the AI assistant after "
               "reading the actual image files on 2026-10-07; they describe "
               "each photograph (viewpoint, lighting, what is in frame) and "
               "support the photo-identification feature of the app. They "
               "are AI visual descriptions, not independent sources.")
    out.append("")
    out.append("COORDINATES AND YEARS (lat, lng, year) for ALL entries were "
               "assigned by the AI assistant on 2026-10-07 from each site's "
               "documented location (Britannica / UNESCO / official pages). "
               "year = primary construction year of the standing fabric "
               "(negative = BCE). They are approximate for large complexes "
               "and multi-site shrines (the pin marks the principal "
               "structure); they are AI-assigned data, not surveyed "
               "positions or independent sources.")
    out.append("")
    out.append("LAYERS OF THE DATABASE")
    out.append("")
    out.append("- BLD-009..018 (week 03 originals): metadata compiled from the "
               "user-attached photographs; per-field sources listed below.")
    out.append("- BLD-019..028 (first expansion, user-approved individually): "
               "text-only entries drafted from the cited authorities; "
               "per-field sources listed below.")
    out.append("- BLD-029.. (bulk expansion, approved for insertion as a "
               "batch): text-only entries drafted from the authorities listed "
               "in each block's INFO SOURCES line. Per-field sources for "
               "these rows are standardized from those authorities "
               "(dates/facts/places 'as documented in' the info sources) "
               "instead of bespoke notes; they are AI-drafted content "
               "pending the user's review, like the layer above.")
    out.append("")
    if tail:
        out.append(tail)
        out.append("")

    out.append("PER-FIELD SOURCES OF INFORMATION (BLD-019..028, first "
               "expansion):")
    out.append("")
    for r in first_mod.NEW_BUILDINGS:
        out.append(f"  {r['id']} {r['building']}")
        out.append(f"    DATE source:          {r['date_source']}")
        out.append(f"    FACT source:          {r['fact_source']}")
        out.append(f"    NAMES/PLACES source:  {r['names_places_source']}")
        out.append("")

    CATALOG.write_text("\n".join(out), encoding="utf-8")
    print(f"catalog written ({len(rows)} buildings)")


def main():
    entries = collect_entries()

    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM buildings")
    before = cur.fetchone()[0]
    cur.execute("SELECT LOWER(building) FROM buildings")
    existing = [r[0] for r in cur.fetchall()]
    con.close()
    print(f"database holds {before} buildings; inserting {len(entries)} more")

    errors = validate(entries, existing)
    if errors:
        print("VALIDATION FAILED:")
        for err in errors[:20]:
            print(" -", err)
        raise SystemExit(f"{len(errors)} errors; nothing inserted")
    print("validation OK")

    before, after = insert(entries)
    print(f"inserted {after - before} rows ({before} -> {after})")
    if after < 200:
        raise SystemExit("target of at least 200 buildings not reached")

    write_catalog(load_first_module())
    print("done.")


def load_first_module():
    import importlib.util
    path = HERE / "01_expand_database.py"
    spec = importlib.util.spec_from_file_location("expand_01", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def collect_entries():
    entries = []
    for name in MODULES:
        m = importlib.import_module(name)
        entries.extend(m.ENTRIES)
    return entries


if __name__ == "__main__":
    main()
