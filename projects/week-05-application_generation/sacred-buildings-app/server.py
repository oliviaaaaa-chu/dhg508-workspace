# -*- coding: utf-8 -*-
"""Sacred-buildings app: browse the catalog and ask it questions.

Run from anywhere (no packages to install):

    python sacred-buildings-app/server.py            (open http://localhost:8000)
    PORT=8765 python sacred-buildings-app/server.py  (if 8000 is in use)

The database is the expanded copy built by scripts/01_expand_database.py
and scripts/02_expand_to_200.py from projects/week-03-sacred-buildings/:
200+ buildings, each with English and Traditional-Chinese fields, a
religion tag, and per-field sources. The original 10 entries carry the
week-03 photographs, served by relative path from the week-03 folder; the
text-only entries (BLD-019 onward) have no photograph and the page shows a
placeholder.

The page offers a collapsible catalog (search + religion filters) and an
ask box. For a question, the server retrieves the building rows that
could answer it and gives ONLY those rows to the real DeepSeek model
together with the answering rules, exactly as the week-05 emperors app
does. The model's answer is sent back with the exact rows it saw, so
every claim can be checked. The API key comes from the DEEPSEEK_API_KEY
environment variable, never from a file in Git.
"""

import json
import os
import re
import sqlite3
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECTS = HERE.parents[1]
DB = HERE / "sacred-buildings.sqlite"
IMAGES = PROJECTS / "week-03-sacred-buildings" / "images"
STATIC = HERE / "static"
PORT = int(os.environ.get("PORT", "8000"))
MODEL = "deepseek-chat"
API_URL = "https://api.deepseek.com/chat/completions"

FIELDS = ("id building date fact names_places source image_file "
          "info_sources date_source fact_source names_places_source "
          "religion religion_zh building_zh date_zh fact_zh "
          "names_places_zh photo_desc photo_desc_zh year lat lng")


def load_buildings():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute(f"SELECT {', '.join(FIELDS.split())} FROM buildings ORDER BY id")
    rows = [dict(r) for r in cur.fetchall()]
    con.close()
    return rows


BUILDINGS = load_buildings()
STATS = {
    "buildings": len(BUILDINGS),
    "with_photographs": sum(1 for b in BUILDINGS if b["image_file"]),
    "text_only": sum(1 for b in BUILDINGS if not b["image_file"]),
    "note": "row counts computed by the server from the sqlite database",
}

# ---------------------------------------------------------------------------
# Photo fingerprints and the photo-identification endpoint were removed at
# the user's request (2026-10-07); the photo_desc fields stay in the
# database and feed the description-based retrieval below.
# ---------------------------------------------------------------------------

RULES = """You answer questions about sacred buildings (churches, mosques,
temples, shrines, pagodas, gurdwaras, synagogues, palaces of worship) using
ONLY the rows provided below from a historical database. Non-negotiable rules:

1. No row, no sentence. Every factual claim must trace to a provided row and
   carry its id and source, e.g. [BLD-012: Umayyad historical documentation;
   UNESCO 'Old City of Jerusalem and its Walls']. Do not use your own
   knowledge of religious architecture; it is not a data source.
2. If the provided rows cannot answer the question, say "the data has no
   answer" - do not fill in with common knowledge.
3. If you answer in Chinese, use Traditional characters as the rows' zh
   fields do.
4. A building's dates are a chronology (built, destroyed, rebuilt,
   converted); quote them as the row does instead of collapsing them.
5. Buildings are plural by design: Hagia Sophia, the Dome of the Rock and
   the Western Wall share one precinct; several rows may be true answers to
   one question - give them all.
6. When asked "how many", state the counting rule before the number: the
   database counts one row per building record ({first}..{last}), including
   text-only entries without photographs.
7. If a row doubts itself (a legend, a "by tradition" date, an apocryphal
   story), pass the doubt on as-is.
8. Reply in the language the question is written in.""".format(
    first=BUILDINGS[0]["id"], last=BUILDINGS[-1]["id"])


STOPWORDS = {
    "the", "and", "was", "were", "has", "have", "are", "its", "his", "her",
    "their", "which", "what", "where", "when", "who", "whom", "whose", "how",
    "why", "tell", "about", "under", "over", "built", "build", "building",
    "buildings", "sacred", "show", "list", "give", "name", "names", "many",
    "much", "more", "most", "than", "that", "this", "these", "those", "from",
    "with", "into", "only", "also", "all", "any", "one", "two", "some",
    "between", "made", "make", "does", "did", "can", "could", "would",
    "there", "here", "them", "they", "you", "your",
}


def cjk_runs(text):
    return re.findall(r"[\u3400-\u9fff]+", text)


def zh_substrings(run):
    """2+-character substrings of a CJK run, longest first."""
    for n in range(len(run), 1, -1):
        for i in range(len(run) - n + 1):
            yield run[i:i + n]


def years_in(text):
    out = set()
    for m in re.findall(r"(-?\d{1,4})\s*(?:CE|BCE|AD|BC)?", text):
        y = int(m)
        if -800 < y < 2100:
            out.add(y)
    return out


def building_years(b):
    ys = years_in(b["date"] or "")
    if not ys:
        return None
    return min(ys), max(ys)


def question_terms(question):
    q = question.lower()
    words = []
    for w in re.findall(r"[a-z][a-z'\-]+", q):
        w = re.sub(r"'s$", "", w)
        if len(w) >= 4 and w not in STOPWORDS and w not in words:
            words.append(w)
    return words


def score(row, question):
    """Relevance of a building row to the question."""
    q_years = years_in(question)
    runs = cjk_runs(question)
    words = question_terms(question)
    name = (row["building"] or "").lower()
    place = (row["names_places"] or "").lower()
    rel = (row["religion"] or "").lower()
    body = " ".join((row["date"] or "", row["fact"] or "",
                     row["photo_desc"] or "")).lower()
    hay_zh = " ".join(str(row[k]) for k in
                      ("building_zh", "date_zh", "fact_zh", "names_places_zh",
                       "religion_zh") if row[k])

    s = 0
    for run in runs:
        for sub in zh_substrings(run):
            if sub in (row["building_zh"] or ""):
                s += 6
                break
            if sub in hay_zh:
                s += 3
                break
    for w in words:
        if re.search(rf"\b{re.escape(w)}", name):
            s += 4
        if re.search(rf"\b{re.escape(w)}", place):
            s += 2
        if re.search(rf"\b{re.escape(w)}", rel):
            s += 2
        if re.search(rf"\b{re.escape(w)}", body):
            s += 1
    by = building_years(row)
    if by:
        lo, hi = by
        for y in q_years:
            if lo <= y <= hi:
                s += 4
            elif y in years_in(row["date"] or ""):
                s += 6
    return s


def retrieve(question):
    """Rows that could answer the question. The database is far larger than
    a model prompt: keyword retrieval picks up to 12 rows; if nothing
    scores, a capped sample of the full list goes to the model (with the
    stats so counting questions still have an honest ground)."""
    ranked = sorted(((score(b, question), b) for b in BUILDINGS),
                    key=lambda t: -t[0])
    scored = [(s, b) for s, b in ranked if s > 0]
    picked = [b for s, b in scored if s >= 2]
    if len(picked) < 6:
        # fill up with any rows that scored at all (an architect's name in a
        # date field, a place in a source line) before giving up
        picked = [b for s, b in scored]
    if not picked:
        picked = list(BUILDINGS)[:40]
    return picked[:12]


def ask_deepseek(question, rows, rules=RULES):
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY is not set in this environment")
    clean = []
    for r in rows:
        r = dict(r)
        if r["image_file"] is None:
            r["image_file"] = None
        clean.append(r)
    rows_block = json.dumps(clean, ensure_ascii=False, indent=1)
    prompt = (f"Database rows that may answer the question "
              f"(the ONLY rows you may use):\n{rows_block}\n\n"
              f"Row counts (computed by the server): "
              f"{json.dumps(STATS, ensure_ascii=False)}\n\n"
              f"Question: {question}")
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system", "content": rules},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.3,
        "max_tokens": 1600,
    }).encode("utf-8")
    req = urllib.request.Request(
        API_URL, data=body, method="POST",
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


class Handler(BaseHTTPRequestHandler):

    def _send(self, code, payload, ctype="application/json; charset=utf-8"):
        data = payload if isinstance(payload, bytes) else \
            json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, (STATIC / "index.html").read_bytes(),
                       "text/html; charset=utf-8")
        elif self.path == "/api/buildings":
            self._send(200, {"buildings": BUILDINGS, "stats": STATS})
        elif self.path.startswith("/images/"):
            name = os.path.basename(self.path[len("/images/"):])
            f = IMAGES / name
            if f.is_file():
                self._send(200, f.read_bytes(), "image/jpeg")
            else:
                self._send(404, {"error": "not found"})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/ask":
            self._send(404, {"error": "not found"})
            return
        payload = self._read_json()
        question = payload.get("question", "").strip()
        if not question:
            self._send(400, {"error": "empty question"})
            return
        rows = retrieve(question)
        try:
            answer = ask_deepseek(question, rows)
        except Exception as exc:
            self._send(502, {"error": f"model call failed: {exc}"})
            return
        self._send(200, {"answer": answer, "rows": rows,
                         "model": MODEL, "stats": STATS})

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print(f"serving on http://localhost:{PORT} - model: {MODEL} "
          f"({STATS['buildings']} buildings, {STATS['with_photographs']} with "
          f"photographs)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
