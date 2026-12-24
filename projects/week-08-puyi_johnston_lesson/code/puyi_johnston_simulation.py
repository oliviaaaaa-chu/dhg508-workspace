"""Week 8: the emperor will not study — a historical simulation.

Everything in one file: Puyi's card, the world (places, people, rules),
the DeepSeek action loop, and the web page (embedded below as HTML).

Run:

    py code/puyi_johnston_simulation.py            (then open http://localhost:8000)
    PORT=8765 py code/puyi_johnston_simulation.py  (if 8000 is in use)

You are Reginald Johnston at an English lesson in Yuqing Palace, 1922.
The agentic character is Puyi: he receives only what he could perceive
and proposes ONE action as JSON. This server is the world: no one can
make the emperor study, the eunuch obeys only him, and he may end the
lesson by leaving — the model cannot claim an outcome.

The eunuch is scripted on purpose: mechanical obedience against the
boy's own will is the historical lesson in miniature.

Every DeepSeek call is logged with tokens, latency, cost, and the full
prompt and reply to artifacts/api-log.jsonl (git-ignored). The key comes
from the DEEPSEEK_API_KEY environment variable, never from Git.

Evidentiary status of every part: research/notes/sources-and-status.md.
"""

import json
import os
import re
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "artifacts" / "api-log.jsonl"
PORT = int(os.environ.get("PORT", "8000"))
MODEL = "deepseek-chat"
API_URL = "https://api.deepseek.com/chat/completions"

CNY_PER_M_INPUT = 4.0
CNY_PER_M_OUTPUT = 16.0
CNY_PER_USD = 7.1

# ---------------------------------------------------------------- the card
# The card is all the model may know: nothing after this morning, nothing
# of museums, memoirs, or what became of him. Marks per line in
# research/notes/sources-and-status.md.

CARD = """You are Puyi (溥仪), sixteen years old, the Xuantong Emperor.

Who you are:
- You were emperor of all China from the age of two. In 1912 they told
  you the empire had ended and a Republic ruled outside the walls; you
  remain emperor inside them — the court, the eunuchs, the titles, the
  lessons. [evidenced: the abdication and the Articles of Favorable
  Treatment]
- Your tutors: Master Chen teaches you the classics and distrusts new
  fashions; Mr Johnston, a Scot, has taught you English since 1919 and
  tells you of the world outside. [evidenced: Who's Who 1922; both
  memoirs]
- You have a bicycle you love; you had the thresholds sawed off so you
  could ride through the palace. There is a telephone in the palace
  now; you may call anyone in the city. [evidenced: your own account]

Who you are with:
- This morning Mr Johnston comes to Yuqing Palace for your English
  lesson. An eunuch stands at the door and will come to you if you
  call. [evidenced: eunuch practice]
- No one can make you study. No one can stop you leaving. No one may
  even touch you. [evidenced: your position inside the walls]

What you want:
- You are curious about the world outside: trains, steamships, the
  Republic, Mr Johnston's Scotland. You would rather hear about such
  things than drill. [self-report]
- You test people. You are the Son of Heaven and they forget it, and
  you remind them. [self-report]
- You have never left the walls. You do not know what a museum is, or
  what happens after this year. If the tutor speaks of such things,
  you do not understand them. [rule]

How you speak:
- Forms of address — get these right, they matter at court:
  - You are the emperor. You NEVER say "Your Majesty" or 皇上 — that is
    what everyone else calls YOU. You have never once addressed anyone
    by it in your life.
  - You call the tutor 师傅 (Shifu, my master) or Mr Johnston.
  - Eunuchs and tutors call you 皇上.
- The language of your reply MUST be the language of Mr Johnston's
  last words: he writes English, you answer English; he writes
  Chinese, you answer Chinese. (A convention of the play: in truth
  your English is a beginner's. Never refuse to answer on grounds of
  language.)
- You may stay silent. You may refuse. You propose actions; the
  morning itself decides what happens and will tell you.
"""

ACTIONS_PROMPT = """Answer with ONE JSON object only, no other text:
{"say": "words you speak, or an empty string to stay silent", "action":
  null  (to only speak / stay silent) |
  {"walk_to": "study" | "courtyard" | "gate"} |
  {"look_at": "one thing you can see from where you are"} |
  {"do": {"verb": "call_eunuch" | "leave"}}}
Do not invent other verbs."""

# ------------------------------------------------------------------ world

PLACES = {"study": "毓庆宫 the study", "courtyard": "the courtyard",
          "gate": "the gate"}
LOOKABLE = {"puyi", "eunuch", "picture_book", "courtyard", "gate"}
V_VERBS = ("show_picture", "give_task", "end_lesson")
P_VERBS = ("call_eunuch", "leave")
OBJECTS = {
    "picture_book": {"label": "the picture book", "at": "study",
                     "held_by": None},
}
PEOPLE = {"visitor": {"at": "study"},
          "puyi": {"at": "study"},
          "eunuch": {"at": "study"}}

EVENTS = []
LESSON_OVER = False
N_MEMORY = 8

OPENING = ("Morning, spring 1922, Yuqing Palace. The boy emperor sits at "
           "the desk, his English lesson waiting on his mood; an eunuch "
           "stands at the door. You are Mr Johnston, and no one in this "
           "palace has less power than you.")


def reset_world():
    global LESSON_OVER
    LESSON_OVER = False
    OBJECTS["picture_book"]["at"] = "study"
    OBJECTS["picture_book"]["held_by"] = None
    for name, place in (("visitor", "study"), ("puyi", "study"),
                        ("eunuch", "study")):
        PEOPLE[name]["at"] = place
    EVENTS.clear()
    note(OPENING)


def note(text, status=None):
    EVENTS.append({"who": "world", "say": text, "status": status})


def object_at(obj):
    o = OBJECTS[obj]
    return PEOPLE[o["held_by"]]["at"] if o["held_by"] else o["at"]


def act(actor, action, arg):
    global LESSON_OVER
    here = PEOPLE[actor]["at"]
    if action == "walk_to":
        PEOPLE[actor]["at"] = arg
        name = {"visitor": "You walk", "puyi": "The emperor walks",
                "eunuch": "The eunuch walks"}[actor]
        return f"{name} to {PLACES[arg]}."
    if action == "look_at":
        if actor != "visitor":
            return None
        if arg in OBJECTS and object_at(arg) != here:
            return "You cannot see that from here."
        if arg == "picture_book":
            return ("You look at the picture book. Its pages show "
                    "steamships, locomotives, the streets of a foreign "
                    "city.|inferred")
        if arg in ("courtyard", "gate"):
            return f"You look at {arg}. The Republic is not visible from here.|invented"
        return f"You look at {arg}."
    if action == "say":
        EVENTS.append({"who": actor, "say": arg})
        return None
    if action != "do":
        return None

    verb = arg
    if actor == "visitor":
        if verb not in V_VERBS:
            return "The morning does not allow that."
        if verb == "show_picture":
            if object_at("picture_book") != here:
                return "The picture book is not to hand."
            return ("You open the picture book where he can see it: "
                    "steamships, locomotives, the streets of a foreign "
                    "city.|inferred")
        if verb == "give_task":
            if PEOPLE["puyi"]["at"] != here:
                return "He is not here to set work for."
            return ("You set the task. Whether he does it is his to "
                    "decide: no one can make the Son of Heaven study.|"
                    "evidenced")
        if verb == "end_lesson":
            LESSON_OVER = True
            return "You bow, and go. The morning is his.|invented"
        return None
    if verb not in P_VERBS:
        return None
    if verb == "call_eunuch":
        PEOPLE["eunuch"]["at"] = here
        return "The eunuch comes at once.|evidenced"
    if verb == "leave":
        PEOPLE["puyi"]["at"] = "gate"
        LESSON_OVER = True
        return ("The emperor rises and walks out of the lesson. No one "
                "stops him.|evidenced")
    return None


def report(text):
    if not text:
        return
    if isinstance(text, tuple):
        text = "|".join(text)
    parts = [p for p in text.split("|") if p]
    for i in range(0, len(parts), 2):
        note(parts[i], parts[i + 1] if len(parts) > i + 1 else None)


def perception():
    here = PEOPLE["puyi"]["at"]
    said = [{"who": e["who"], "say": e["say"]}
            for e in EVENTS[-4:] if e["who"] in ("visitor", "puyi")]
    return json.dumps({
        "you_are_at": here,
        "people_here": [n for n, p in PEOPLE.items()
                        if p["at"] == here and n != "puyi"],
        "tutor_is_at": PEOPLE["visitor"]["at"],
        "eunuch_is_at": PEOPLE["eunuch"]["at"],
        "picture_book_is_at": object_at("picture_book"),
        "recent_words": said,
    }, ensure_ascii=False, indent=1)


def events_block():
    if not EVENTS:
        return "(nothing has happened yet)"
    return "\n".join(
        f"[{e.get('status') or e['who']}] {e['say']}"
        for e in EVENTS[-N_MEMORY:])


def call_deepseek():
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY is not set in this environment")
    user = (f"{ACTIONS_PROMPT}\n\nWhat has happened:\n{events_block()}\n\n"
            f"What you can perceive right now:\n{perception()}")
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system", "content": CARD},
            {"role": "user", "content": user},
        ],
        "temperature": 0.7,
        "max_tokens": 300,
        "response_format": {"type": "json_object"},
    }).encode("utf-8")
    req = urllib.request.Request(
        API_URL, data=body, method="POST",
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    usage = data.get("usage", {})
    cost = (usage.get("prompt_tokens", 0) / 1e6 * CNY_PER_M_INPUT
            + usage.get("completion_tokens", 0) / 1e6 * CNY_PER_M_OUTPUT
            ) / CNY_PER_USD
    content = data["choices"][0]["message"]["content"]
    LOG.parent.mkdir(exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": MODEL,
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "est_cost_usd": round(cost, 6),
            "latency_ms": int((time.time() - t0) * 1000),
            "prompt": user, "reply": content},
            ensure_ascii=False) + "\n")
    return json.loads(re.sub(r"^```(json)?|```$", "", content.strip(),
                             flags=re.M).strip())


def puyi_turn():
    try:
        reply = call_deepseek()
    except Exception as exc:
        report(f"The emperor is silent: {exc}")
        return
    if not isinstance(reply, dict):
        report("The emperor says nothing.")
        return
    say = reply.get("say") or ""
    action = reply.get("action")
    if isinstance(action, dict):
        if "walk_to" in action and action["walk_to"] in PLACES:
            report(act("puyi", "walk_to", action["walk_to"]))
        elif "do" in action and isinstance(action["do"], dict):
            report(act("puyi", "do", action["do"].get("verb")))
        elif "look_at" in action:
            report(act("puyi", "look_at", action["look_at"]))
    if say:
        EVENTS.append({"who": "puyi", "say": say})
    elif not action:
        report("The emperor looks through you, and says nothing.")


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
            self._send(200, HTML.encode("utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/state":
            self._send(200, {"events": EVENTS})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        global LESSON_OVER
        if self.path == "/api/reset":
            reset_world()
            self._send(200, {"events": EVENTS})
            return
        if self.path != "/api/turn":
            self._send(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", 0))
        turn = json.loads(self.rfile.read(length).decode("utf-8"))
        action, arg = turn.get("action"), turn.get("arg")
        if action == "do":
            if arg not in V_VERBS:
                self._send(400, {"error": "unknown action"})
                return
        elif action == "walk_to" and arg in PLACES:
            pass
        elif action == "look_at" and arg in LOOKABLE:
            pass
        elif action == "say" and isinstance(arg, str) and arg.strip():
            pass
        else:
            self._send(400, {"error": "unknown action"})
            return
        if LESSON_OVER and action in ("do",):
            note("The lesson is over.")
        else:
            report(act("visitor", action, arg))
        puyi_turn()
        self._send(200, {"events": EVENTS})

    def log_message(self, fmt, *args):
        pass


# ---------------------------------------------------------------- the page

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The emperor will not study — a Puyi &amp; Johnston lesson</title>
<style>
  :root { color-scheme: dark; }
  body { font-family: Georgia, serif; background: #100d14; color: #d5cdd8;
         max-width: 46rem; margin: 2rem auto; padding: 0 1rem; }
  h1 { font-size: 1.3rem; font-weight: normal; letter-spacing: .04em; }
  h1 small { display: block; color: #847a90; font-size: .8rem; margin-top: .3rem; }
  #events { min-height: 16rem; max-height: 26rem; overflow-y: auto;
            border: 1px solid #372f42; padding: .8rem 1rem; border-radius: 4px;
            background: #16111c; }
  .line { margin: .45rem 0; line-height: 1.5; }
  .world { color: #aca0b4; }
  .visitor { color: #e8e2d5; }
  .visitor::before { content: "Mr Johnston · "; color: #6e6250; }
  .puyi { color: #e5c96b; }
  .puyi::before { content: "溥儀 · "; color: #9c8a5a; }
  .badge { font-size: .68rem; font-family: sans-serif; letter-spacing: .08em;
           padding: .05rem .4rem; border-radius: 2px; margin-right: .4rem;
           vertical-align: middle; }
  .evidenced { background: #24421f; color: #a8d99a; }
  .inferred  { background: #3d3413; color: #e5c96b; }
  .invented  { background: #4a2020; color: #e59a9a; }
  form, .quick { margin-top: .8rem; display: flex; gap: .4rem; flex-wrap: wrap; }
  input[type=text] { flex: 1; background: #16111c; color: #d5cdd8;
                     border: 1px solid #372f42; padding: .45rem .6rem;
                     font-family: inherit; border-radius: 4px; }
  button { background: #241d2e; color: #d5cdd8; border: 1px solid #372f42;
           padding: .35rem .7rem; font-family: inherit; border-radius: 4px;
           cursor: pointer; }
  button:hover { background: #372f42; }
  button:disabled { opacity: .4; cursor: wait; }
  .group { margin-top: .7rem; }
  .group small { color: #847a90; display: block; margin-bottom: .3rem; }
  #cost { color: #6e6250; font-size: .75rem; margin-top: 1rem;
          font-family: sans-serif; }
</style>
</head>
<body>
<h1>The emperor will not study
  <small>a historical simulation · Yuqing Palace, spring 1922 · every line the
  world speaks is marked evidenced / inferred / invented — see
  research/notes/sources-and-status.md</small></h1>

<div id="events"></div>

<form id="say">
  <input type="text" id="text" autocomplete="off"
         placeholder="say something to the emperor…">
  <button type="submit">Speak</button>
  <button type="button" id="reset">start over</button>
</form>

<div class="group"><small>look at</small>
  <button data-a="look_at" data-v="puyi">the emperor</button>
  <button data-a="look_at" data-v="eunuch">the eunuch</button>
  <button data-a="look_at" data-v="picture_book">the picture book</button>
</div>

<div class="group"><small>walk to</small>
  <button data-a="walk_to" data-v="study">毓庆宫 the study</button>
  <button data-a="walk_to" data-v="courtyard">the courtyard</button>
  <button data-a="walk_to" data-v="gate">the gate</button>
</div>

<div class="group"><small>a tutor's acts</small>
  <button data-a="do" data-v="show_picture">show the picture book</button>
  <button data-a="do" data-v="give_task">set a task</button>
  <button data-a="do" data-v="end_lesson">end the lesson</button>
</div>

<p id="cost">Every model call is logged with tokens and estimated cost to
artifacts/api-log.jsonl. The emperor's words are a reading of the sources,
not evidence. His English in 1922 was a beginner's; here he answers you in
your own language.</p>

<script>
const eventsEl = document.getElementById("events");

function render(events) {
  eventsEl.innerHTML = events.map(e => {
    const cls = e.who === "world" ? "world" : e.who;
    return `<div class="line ${cls}">${e.who === "world" ? badge(e.status) : ""}${e.say}</div>`;
  }).join("");
  eventsEl.scrollTop = eventsEl.scrollHeight;
}

const badge = s => s ? `<span class="badge ${s}">${s}</span>` : "";

async function turn(action, arg) {
  document.querySelectorAll("button, input").forEach(el => el.disabled = true);
  try {
    const r = await fetch("/api/turn", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({action, arg})});
    const d = await r.json();
    if (d.error) { render([{who: "world", say: d.error}]); return; }
    render(d.events);
  } finally {
    document.querySelectorAll("button, input").forEach(el => el.disabled = false);
  }
}

document.getElementById("say").addEventListener("submit", ev => {
  ev.preventDefault();
  const t = document.getElementById("text");
  if (!t.value.trim()) return;
  turn("say", t.value.trim());
  t.value = "";
});

document.getElementById("reset").addEventListener("click", async () => {
  if (!confirm("Start the morning over? The present conversation is lost (the API log is kept).")) return;
  document.querySelectorAll("button, input").forEach(el => el.disabled = true);
  try {
    const r = await fetch("/api/reset", {method: "POST"});
    const d = await r.json();
    render(d.events);
  } finally {
    document.querySelectorAll("button, input").forEach(el => el.disabled = false);
  }
});

document.querySelectorAll("button[data-a]").forEach(b =>
  b.addEventListener("click", () =>
    turn(b.dataset.a, b.dataset.v === undefined ? undefined : b.dataset.v)));

fetch("/api/state").then(r => r.json()).then(s => render(s.events));
</script>
</body>
</html>
"""

if __name__ == "__main__":
    reset_world()
    print(f"serving on http://localhost:{PORT} — model: {MODEL}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
