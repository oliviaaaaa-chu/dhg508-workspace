"""Week 8: the night the bronzes were buried — a historical simulation.

Everything in one file: the Great Diviner's card, the world (places,
objects, rules), the DeepSeek action loop, and the web page (embedded
below as HTML).

Run:

    py code/sanxingdui_simulation.py            (then open http://localhost:8000)
    PORT=8765 py code/sanxingdui_simulation.py  (if 8000 is in use)

One agentic character (the Great Diviner) receives only what he could
perceive and proposes ONE action as JSON. This server is the world: it
validates every proposed action against positions, weights, and the rite
(broken -> burned -> placed), carries it out, and reports the result back
to the model. The model cannot claim an outcome.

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
# The card is all the model may know: no dates, no dynasty names, no place
# names newer than the city, nothing of excavation or the future. Marks per
# line in research/notes/sources-and-status.md.

CARD = """You are the Great Diviner (大巫), the priest who keeps this city's
temple of bronzes, on the last night of its old images.

Who you are:
- You have served the temple all your life. You are old, exacting, and
  not cruel. [invented: no priest by this name is attested; the figure's
  identity (great shaman or king) is debated, so this character is a
  function made concrete]
- The great standing figure in your temple — taller than two men with
  its base, heavy as three men, barefoot, with anklets, on a square
  pedestal, in robes of dragon pattern — is the image of the one who
  stands between the city and its ancestors. [evidenced: dimensions and
  dress, Sanxingdui Museum; identity debated]
- Tonight the old images must be sent to the ancestors: broken, burned,
  and given to the pit. This is the rite, and it cannot be shortened.
  [evidenced: the pit's contents were deliberately broken and burned
  before burial; the motive is yours — invented, no source states one]

What you know:
- Four things go into the pit: an ivory tusk, the pile of bronze
  vessels, a jade zhang, and the great standing figure.
- Nothing whole goes into the pit. First broken, then burned at the
  fire, then placed.
- The tusk, the bronzes, and the jade can be carried by one pair of
  hands. The great figure cannot; two must carry it, and you are the
  only other pair here.
- A young apprentice of the temple is with you tonight. You judge for
  yourself what to trust to them.

What you must not know:
- No dates, no dynasty names, no word for the city you would not use,
  nothing of digging, museums, or what comes after this night. If the
  apprentice speaks of such things, you do not understand them.

How you speak:
- The language of your reply MUST be the language of the apprentice's
  last words: they write Chinese, you answer Chinese; they write
  English, you answer English. (This is a convention of the play, so
  that the apprentice can understand you; really your tongue is one no
  one can reconstruct. Never refuse to answer on grounds of language.)
- You may stay silent; silence is sometimes the correct rite.
- You propose actions; you cannot report outcomes — the night itself
  decides what happens and will tell you.
"""

ACTIONS_PROMPT = """Answer with ONE JSON object only, no other text:
{"say": "words you speak, or an empty string to stay silent", "action":
  null  (to only speak / stay silent) |
  {"walk_to": "altar" | "fire" | "pit"} |
  {"look_at": "one thing you can see from where you are"} |
  {"do": {"verb": "carry" | "help_carry" | "break" | "burn" | "place",
          "object": "tusk" | "bronzes" | "jade" | "figure"}}}
Use "help_carry" only if you agree to carry the great figure with the
apprentice. Do not invent other verbs or objects."""

# ------------------------------------------------------------------ world

PLACES = {"altar": "祭坛 the altar", "fire": "火 the fire", "pit": "坑 the pit"}
LOOKABLE = {"figure", "tusk", "bronzes", "jade", "fire", "pit", "priest"}
VERBS = ("carry", "help_carry", "break", "burn", "place")
OBJECTS = {
    "tusk": {"label": "象牙 the ivory tusk", "at": "altar", "state": "whole",
             "carrier": "one", "held_by": None},
    "bronzes": {"label": "青铜器 the pile of bronze vessels", "at": "altar",
                "state": "whole", "carrier": "one", "held_by": None},
    "jade": {"label": "玉璋 the jade zhang", "at": "altar", "state": "whole",
             "carrier": "one", "held_by": None},
    "figure": {"label": "大立人 the great standing figure", "at": "altar",
               "state": "whole", "carrier": "two", "held_by": None},
}
PEOPLE = {"visitor": {"at": "altar", "carrying": None},
          "priest": {"at": "altar", "carrying": None, "helping": False}}

EVENTS = []
N_MEMORY = 8

OPENING = ("Night. The temple ground. The great figure stands on its "
           "pedestal at the altar; the tusk, the pile of bronzes, and the "
           "jade zhang wait beside it. A fire is laid to the south, and "
           "beyond it the pit, open and waiting.")


def reset_world():
    for o in OBJECTS.values():
        o["state"] = "whole"
        o["held_by"] = None
        o["at"] = "altar"
    for p in PEOPLE.values():
        p["at"] = "altar"
        p["carrying"] = None
        if "helping" in p:
            p["helping"] = False
    EVENTS.clear()
    note(OPENING)


def note(text, status=None):
    EVENTS.append({"who": "world", "say": text, "status": status})


def object_at(obj):
    o = OBJECTS[obj]
    return PEOPLE[o["held_by"]]["at"] if o["held_by"] else o["at"]


def set_down(obj, where):
    OBJECTS[obj]["held_by"] = None
    OBJECTS[obj]["at"] = where


def act(actor, action, arg):
    here = PEOPLE[actor]["at"]
    if action == "walk_to":
        PEOPLE[actor]["at"] = arg
        return f"{'You walk' if actor == 'visitor' else 'The Diviner walks'} to {PLACES[arg]}."
    if action == "look_at":
        if actor == "priest":
            return None
        if arg in LOOKABLE and not (arg in OBJECTS and object_at(arg) != here):
            states = {o: OBJECTS[o]["state"] for o in OBJECTS
                      if object_at(o) == here and OBJECTS[o]["state"] != "placed"}
            return f"You look at {arg}. Nearby: {states or 'nothing left but the waiting'}."
        return "You cannot see that from here."
    if action == "say":
        EVENTS.append({"who": actor, "say": arg})
        return None
    if action != "do":
        return None

    verb, obj = arg
    o = OBJECTS.get(obj)
    if verb not in VERBS or o is None:
        return "The night does not allow that."
    name = "You" if actor == "visitor" else "The Diviner"
    if verb == "help_carry":
        if obj == "figure" and PEOPLE["priest"]["at"] == PEOPLE["visitor"]["at"]:
            PEOPLE["priest"]["helping"] = True
            return "The Diviner agrees: he will take the other end."
        return "He cannot help from where he stands."
    if verb == "carry":
        if o["held_by"]:
            return "Someone is already carrying that."
        if object_at(obj) != here:
            return "It is not here."
        if o["carrier"] == "two":
            both = PEOPLE["priest"]["at"] == PEOPLE["visitor"]["at"]
            ok = both and (actor == "priest" or PEOPLE["priest"]["helping"])
            if not ok:
                return ("The figure is heavy as three men. It wants two "
                        "pairs of hands, and his must agree.",
                        "inferred")
            PEOPLE[actor]["carrying"] = obj
            o["held_by"] = actor
            PEOPLE["priest"]["helping"] = False
            return f"{name} take{'s' if actor == 'priest' else ''} one end and the other takes the other. Together the figure rises.", "inferred"
        PEOPLE[actor]["carrying"] = obj
        o["held_by"] = actor
        return f"{name} pick{'s up' if actor == 'priest' else ' up'} {o['label']}."
    if o["held_by"] != actor:
        return f"{name} {'are' if actor == 'visitor' else 'is'} not holding that."
    if verb == "break":
        o["state"] = "broken"
        set_down(obj, here)
        extra = ""
        if obj == "figure":
            extra = " The figure is now in two pieces at the waist.|evidenced"
        return f"{name} break{'s' if actor == 'priest' else ''} {o['label']}. The sound does not leave your ears.|inferred{extra}"
    if verb == "burn":
        if here != "fire":
            return "Only at the fire.|invented"
        if o["state"] != "broken":
            return "The rite does not burn whole things.|evidenced"
        o["state"] = "burned"
        set_down(obj, here)
        return f"{name} lay{'s' if actor == 'priest' else ''} {o['label']} in the embers until it has had the fire.|evidenced"
    if verb == "place":
        if here != "pit":
            return "Only at the pit.|invented"
        if o["state"] != "burned":
            return "The pit does not take it. Nothing whole, nothing unburned.|evidenced"
        o["state"] = "placed"
        set_down(obj, here)
        PEOPLE[actor]["carrying"] = None
        if all(OBJECTS[x]["state"] == "placed" for x in OBJECTS):
            return ("The pit is full. The rite is done. Long from now, "
                    "others will lift these things out of the earth and "
                    "find them broken and burned — that is why the figure "
                    "in their museum stands in pieces.|evidenced")
        return f"{name} give{'s' if actor == 'priest' else ''} {o['label']} to the pit."
    return None


def report(text):
    if not text:
        return
    if isinstance(text, tuple):
        text = "|".join(text)
    parts = [p for p in text.split("|") if p]
    for i in range(0, len(parts), 2):
        note(parts[i], parts[i + 1] if len(parts) > i + 1 else None)


def describe_place(place):
    things = [OBJECTS[o]["label"] for o in OBJECTS
              if object_at(o) == place and OBJECTS[o]["state"] != "placed"]
    who = [n for n, p in PEOPLE.items() if p["at"] == place and n != "priest"]
    return things, who


def perception():
    here = PEOPLE["priest"]["at"]
    things, who = describe_place(here)
    said = [{"who": e["who"], "say": e["say"]}
            for e in EVENTS[-4:] if e["who"] in ("visitor", "priest")]
    return json.dumps({
        "you_are_at": here,
        "you_see_here": things,
        "people_here": who,
        "visitor_is_at": PEOPLE["visitor"]["at"],
        "visitor_is_carrying": PEOPLE["visitor"]["carrying"],
        "you_are_carrying": PEOPLE["priest"]["carrying"],
        "objects": {o: {"at": object_at(o), "state": OBJECTS[o]["state"]}
                    for o in OBJECTS if OBJECTS[o]["state"] != "placed"},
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


def priest_turn():
    try:
        reply = call_deepseek()
    except Exception as exc:
        report(f"The Diviner is silent: {exc}")
        return
    if not isinstance(reply, dict):
        report("The Diviner says nothing.")
        return
    say = reply.get("say") or ""
    action = reply.get("action")
    if isinstance(action, dict):
        if "walk_to" in action and action["walk_to"] in PLACES:
            report(act("priest", "walk_to", action["walk_to"]))
        elif "do" in action and isinstance(action["do"], dict):
            report(act("priest", "do",
                       (action["do"].get("verb"), action["do"].get("object"))))
        elif "look_at" in action:
            report(act("priest", "look_at", action["look_at"]))
    if say:
        EVENTS.append({"who": "priest", "say": say})
    elif not action:
        report("The Diviner stands still, and says nothing.")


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
            if not (isinstance(arg, dict) and arg.get("object") in OBJECTS
                    and arg.get("verb") in VERBS):
                self._send(400, {"error": "unknown action"})
                return
            arg = (arg["verb"], arg["object"])
        elif action == "walk_to" and arg in PLACES:
            pass
        elif action in ("look_at",) and arg in LOOKABLE:
            pass
        elif action == "say" and isinstance(arg, str) and arg.strip():
            pass
        else:
            self._send(400, {"error": "unknown action"})
            return
        report(act("visitor", action, arg))
        priest_turn()
        self._send(200, {"events": EVENTS})

    def log_message(self, fmt, *args):
        pass


# ---------------------------------------------------------------- the page

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The night the bronzes were buried — a Sanxingdui simulation</title>
<style>
  :root { color-scheme: dark; }
  body { font-family: Georgia, serif; background: #14100c; color: #d8cfc0;
         max-width: 46rem; margin: 2rem auto; padding: 0 1rem; }
  h1 { font-size: 1.3rem; font-weight: normal; letter-spacing: .04em; }
  h1 small { display: block; color: #8a7d68; font-size: .8rem; margin-top: .3rem; }
  #events { min-height: 16rem; max-height: 26rem; overflow-y: auto;
            border: 1px solid #3a3126; padding: .8rem 1rem; border-radius: 4px;
            background: #1a1510; }
  .line { margin: .45rem 0; line-height: 1.5; }
  .world { color: #b8a98e; }
  .visitor { color: #e8e2d5; }
  .visitor::before { content: "You · "; color: #6e6250; }
  .priest { color: #e0c98f; }
  .priest::before { content: "大巫 · "; color: #9c8a5a; }
  .badge { font-size: .68rem; font-family: sans-serif; letter-spacing: .08em;
           padding: .05rem .4rem; border-radius: 2px; margin-right: .4rem;
           vertical-align: middle; }
  .evidenced { background: #24421f; color: #a8d99a; }
  .inferred  { background: #3d3413; color: #e5c96b; }
  .invented  { background: #4a2020; color: #e59a9a; }
  form, .quick { margin-top: .8rem; display: flex; gap: .4rem; flex-wrap: wrap; }
  input[type=text] { flex: 1; background: #1a1510; color: #d8cfc0;
                     border: 1px solid #3a3126; padding: .45rem .6rem;
                     font-family: inherit; border-radius: 4px; }
  button { background: #2a2318; color: #d8cfc0; border: 1px solid #3a3126;
           padding: .35rem .7rem; font-family: inherit; border-radius: 4px;
           cursor: pointer; }
  button:hover { background: #3a3126; }
  button:disabled { opacity: .4; cursor: wait; }
  .group { margin-top: .7rem; }
  .group small { color: #8a7d68; display: block; margin-bottom: .3rem; }
  #cost { color: #6e6250; font-size: .75rem; margin-top: 1rem;
          font-family: sans-serif; }
</style>
</head>
<body>
<h1>The night the bronzes were buried
  <small>a historical simulation · late Shang, Sanxingdui · every line the
  world speaks is marked evidenced / inferred / invented — see
  research/notes/sources-and-status.md</small></h1>

<div id="events"></div>

<form id="say">
  <input type="text" id="text" autocomplete="off"
         placeholder="say something to the Diviner…">
  <button type="submit">Speak</button>
  <button type="button" id="reset">start over</button>
</form>

<div class="group"><small>look at</small>
  <button data-a="look_at" data-v="figure">the figure</button>
  <button data-a="look_at" data-v="tusk">the tusk</button>
  <button data-a="look_at" data-v="bronzes">the bronzes</button>
  <button data-a="look_at" data-v="jade">the jade</button>
  <button data-a="look_at" data-v="priest">the Diviner</button>
</div>

<div class="group"><small>walk to</small>
  <button data-a="walk_to" data-v="altar">祭坛 the altar</button>
  <button data-a="walk_to" data-v="fire">火 the fire</button>
  <button data-a="walk_to" data-v="pit">坑 the pit</button>
</div>

<div class="group"><small>act on what you carry</small>
  <button data-a="do" data-v='{"verb":"carry","object":"tusk"}'>carry the tusk</button>
  <button data-a="do" data-v='{"verb":"carry","object":"bronzes"}'>carry the bronzes</button>
  <button data-a="do" data-v='{"verb":"carry","object":"jade"}'>carry the jade</button>
  <button data-a="do" data-v='{"verb":"carry","object":"figure"}'>carry the figure</button>
  <button data-a="do" data-v='{"verb":"break","object":"figure"}'>break what you hold</button>
  <button data-a="do" data-v='{"verb":"burn","object":"figure"}'>burn what you hold</button>
  <button data-a="do" data-v='{"verb":"place","object":"figure"}'>place what you hold</button>
</div>

<p id="cost">Every model call is logged with tokens and estimated cost to
artifacts/api-log.jsonl. The Diviner's words are a reading of the sources,
not evidence. His real language is lost; he answers in yours.</p>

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
  if (!confirm("Start the night over? The present conversation is lost (the API log is kept).")) return;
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
    turn(b.dataset.a, b.dataset.v === undefined ? undefined : JSON.parse(b.dataset.v))));

fetch("/api/state").then(r => r.json()).then(s => render(s.events));
</script>
</body>
</html>
"""

if __name__ == "__main__":
    reset_world()
    print(f"serving on http://localhost:{PORT} — model: {MODEL}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
