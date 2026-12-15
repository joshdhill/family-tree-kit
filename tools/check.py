#!/usr/bin/env python3
"""Check data/ before anything is published. Run it before every commit.

    python3 tools/check.py          # report problems; exit code 1 if anything would break the site
    python3 tools/check.py --fix    # also add missing places to places.csv and look up their map positions

ERRORS stop the publish (the GitHub Action runs this first). WARNINGS are things to fix when you can.
"""
import os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402
import places as PLC  # noqa: E402

ONLINE_TREE = re.compile(r"family ?tree|member tree|online tree|find ?a ?grave|geni\b|wikitree|ancestry\.com member|"
                         r"public member|myheritage tree|rootsweb|pedigree resource|ancestral file|one world tree|"
                         r"family ?search (family )?tree|werelate", re.I)
AGENT_NAMES = re.compile(r"\b(Claude|Muse|Gemini|ChatGPT|GPT-?\d|Copilot|Codex|Grok|Perplexity|the AI|an AI|LLM)\b")
SOLID_LINE = re.compile(r"^Solid( on indirect evidence)? \(\d{1,2} [A-Z][a-z]{2,8} \d{4}\):")


def main():
    fix = "--fix" in sys.argv
    errs, warns = [], []
    E, W = errs.append, warns.append
    if not os.path.exists(os.path.join(D.DATA, "site.json")):
        E("data/site.json is missing")
    for name, cols in D.COLUMNS.items():
        p = D.path(name)
        if not os.path.exists(p):
            W(f"data/{name}.csv is missing (an empty one with just the header row is fine)"); continue
        head = open(p, encoding="utf-8-sig").readline().strip().lower().split(",")
        req = {"people": ["id", "name", "father", "mother", "status"], "sources": ["key", "title"], "places": ["name", "lat", "lon"],
               "events": ["person", "date", "place", "what"], "military": ["person", "war"], "pictures": ["file", "person", "type"],
               "news": ["date", "title", "text"], "stories": ["person", "title", "text"], "relatives": ["id", "name", "parents"]}[name]
        miss = [c for c in req if c not in head]
        if miss: E(f"data/{name}.csv is missing column(s): {', '.join(miss)} (see DATA.md)")
    if fix:
        added = add_missing_places()
        n, missing = PLC.fill(quiet=True)
        print(f"--fix: added {added} new places to places.csv, found map positions for {n}" + (f"; {len(missing)} still need lat/lon by hand" if missing else ""))
    T = D.Tree()
    if not T.people:
        print("data/people.csv has nobody in it yet. Start with SETUP.md (or AGENTS.md, section 11)."); return 0
    if T.root not in T.by: E(f"site.json root '{T.root}' is not an id in people.csv")

    # ---- people ----
    ids = Counter(p.get("id", "") for p in T.people)
    for i, n in ids.items():
        if not i: E("people.csv has a row with no id")
        elif n > 1: E(f"people.csv: id '{i}' is used {n} times")
        elif not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", i): E(f"people.csv: id '{i}' must be letters, digits, _ or - (starting with a letter)")
    src_keys = {s["key"] for s in T.sources if s.get("key")}
    for k, n in Counter(s.get("key") for s in T.sources).items():
        if n > 1: E(f"sources.csv: key '{k}' is used {n} times")
    src_title = {s["key"]: s.get("title", "") for s in T.sources}
    gen = T.generations()
    byy = T.birth_years()
    kids = Counter()
    for p in T.people:
        for k in ("father", "mother"):
            if p.get(k): kids[p[k]] += 1
    for p in T.people:
        i, nm = p.get("id"), p.get("name") or "?"
        who = f"{i} ({nm})"
        if not p.get("name"): E(f"{i}: no name")
        for k, sx in (("father", "f"), ("mother", "m")):
            x = p.get(k)
            if not x: continue
            if x not in T.by: E(f"{who}: {k} '{x}' is not an id in people.csv"); continue
            if x == i: E(f"{who}: is their own {k}")
            if (T.by[x].get("sex") or "").lower()[:1] == sx: W(f"{who}: {k} {x} is marked sex '{sx}'")
            yb, yp = D.year_of(p.get("born_date")), D.year_of(T.by[x].get("born_date"))
            if yb and yp:
                gap = yb - yp
                if gap < 0: E(f"{who}: born {yb}, before their {k} {x} (born {yp})")
                elif gap < 13: W(f"{who}: {k} {x} would have been {gap} at the birth; check the link")
                elif gap > (75 if k == "father" else 52): W(f"{who}: {k} {x} would have been {gap} at the birth; check the link")
            yd = D.year_of(T.by[x].get("died_date"))
            if yb and yd and not D.is_approx(T.by[x].get("died_date")) and yd < yb - (1 if k == "father" else 0):
                W(f"{who}: {k} {x} died in {yd}, before this birth in {yb}; check the link")
        if i in T.by and i not in gen and T.root in T.by:
            E(f"{who}: not an ancestor of the root person {T.root}. people.csv is only the root and their direct ancestors; "
              "put brothers, sisters and other kin in relatives.csv, or link this person as someone's father or mother")
        if kids[i] > 1:
            W(f"{who}: is the parent of {kids[i]} people in the tree (cousins married?). The site shows them once.")
        st = (p.get("status") or "").strip().lower()
        if i != T.root and st not in D.STATUS:
            E(f"{who}: status '{p.get('status')}' must be Confirmed, Solid, Not yet proven or Lead")
        lvl = T.status(p)
        srcs = D.split(p.get("sources"))
        for s in srcs:
            if s not in src_keys: E(f"{who}: source '{s}' is not a key in sources.csv")
        if i != T.root and lvl in ("high", "good") and not T.is_living(p, byy):
            if not srcs:
                E(f"{who}: is {D.STATUS_WORD[lvl]} but lists no sources")
            elif [s for s in srcs if s != "family"] and all(ONLINE_TREE.search(src_title.get(s, "")) for s in srcs if s != "family"):
                W(f"{who}: is {D.STATUS_WORD[lvl]} but every source looks like an online tree or Find a Grave, which are leads, not proof")
            if not any(SOLID_LINE.match(x) for x in D.paragraphs(p.get("story"))) and gen.get(i, 0) >= 2 and "family" not in srcs:
                W(f"{who}: is {D.STATUS_WORD[lvl]} but the story has no 'Solid (15 Dec 2026): ...' paragraph giving the proof")
        if AGENT_NAMES.search(" ".join([p.get("story", ""), p.get("still_to_find", "")])):
            W(f"{who}: the story names an AI or helper ({AGENT_NAMES.search(p.get('story', '') + p.get('still_to_find', '')).group(0)}); cards should read like a family history")
        for x in D.paragraphs(p.get("story")):
            if x.startswith("Solid") and not SOLID_LINE.match(x):
                W(f"{who}: a 'Solid' paragraph should start exactly like 'Solid (15 Dec 2026):' so the Facts tab can list it")
        for f in ("born_date", "died_date"):
            v = p.get(f)
            if v and not D.year_of(v): W(f"{who}: {f} '{v}' has no year in it")
        if (p.get("adopted") or "") and not set(x[:1].lower() for x in D.split(p["adopted"])) <= {"f", "m"}:
            E(f"{who}: adopted must be f, m or f; m")
    # a loop (someone their own ancestor)
    for p in T.people:
        seen, q = set(), [p.get("father"), p.get("mother")]
        while q:
            x = q.pop()
            if not x or x not in T.by or x in seen: continue
            if x == p["id"]: E(f"{p['id']}: is their own ancestor (a loop in father/mother links)"); break
            seen.add(x); q += [T.by[x].get("father"), T.by[x].get("mother")]

    # ---- other files ----
    known_places = {D.place_name(r["name"]).lower() for r in T.places if r.get("name")}
    for r in T.places:
        if r.get("name") and (r.get("lat") or r.get("lon")):
            try:
                la, lo = float(r["lat"]), float(r["lon"])
                if not (-90 <= la <= 90 and -180 <= lo <= 180): raise ValueError
            except ValueError:
                E(f"places.csv: '{r['name']}' has a bad lat/lon ({r.get('lat')}, {r.get('lon')})")
    need_place = set()
    for p in T.people:
        for f in ("born_place", "died_place"):
            if p.get(f): need_place.add(D.place_name(p[f]))
    for n, e in enumerate(T.events, 2):
        if e.get("person") not in T.by: E(f"events.csv row {n}: person '{e.get('person')}' is not in people.csv")
        if not D.decimal_year(e.get("date")): E(f"events.csv row {n}: date '{e.get('date')}' has no year")
        if (e.get("what") or "").strip().lower() not in D.WHAT: W(f"events.csv row {n}: what '{e.get('what')}' should be born, lived, married, died or war")
        if e.get("place"): need_place.add(D.place_name(e["place"]))
        else: E(f"events.csv row {n}: no place")
    nopos = [x for x in need_place if x.lower() not in known_places or not (T.place(x) or {}).get("lat")]
    if nopos:
        W(f"{len(nopos)} places have no map position in places.csv yet (run python3 tools/check.py --fix): " + "; ".join(sorted(nopos)[:8]) + (" ..." if len(nopos) > 8 else ""))
    import json
    wars = {w["key"] for w in json.load(open(os.path.join(D.ROOT, "site", "wars.json"), encoding="utf-8"))["wars"]} | {w.get("key") for w in T.site.get("extra_wars", [])}
    for n, m in enumerate(T.military, 2):
        if m.get("person") not in T.by: E(f"military.csv row {n}: person '{m.get('person')}' is not in people.csv")
        lst = (m.get("list") or "served").lower()
        if not lst.startswith("draft") and m.get("war") not in wars: E(f"military.csv row {n}: war '{m.get('war')}' is not a key in site/wars.json ({', '.join(sorted(wars))})")
        if (m.get("proof") or "").lower() not in ("", "record", "records", "family", "family history", "reported", "not checked"):
            W(f"military.csv row {n}: proof should be record, family or reported")
    for n, s in enumerate(T.stories, 2):
        if s.get("person") not in T.by: E(f"stories.csv row {n}: person '{s.get('person')}' is not in people.csv")
        if s.get("date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s["date"]): E(f"stories.csv row {n}: date must look like 2026-12-15")
    for n, s in enumerate(T.news, 2):
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s.get("date", "")): E(f"news.csv row {n}: date must look like 2026-12-15")
        if s.get("person") and s["person"] not in T.by: W(f"news.csv row {n}: person '{s['person']}' is not in people.csv")
    pics = os.path.join(D.DATA, "pictures")
    for n, r in enumerate(T.pictures, 2):
        f = r.get("file", "")
        if not f or not os.path.exists(os.path.join(pics, f)): E(f"pictures.csv row {n}: data/pictures/{f} does not exist")
        elif not re.search(r"\.(jpe?g|png|webp|gif|tiff?|bmp)$", f, re.I): E(f"pictures.csv row {n}: {f} is not an image (jpg, png, webp)")
        if r.get("person") not in T.by: E(f"pictures.csv row {n}: person '{r.get('person')}' is not in people.csv")
        elif T.is_living(T.by[r["person"]], byy) and (T.site.get("living") or "names") != "full":
            E(f"pictures.csv row {n}: {r['person']} is living; living people's pictures stay off the site")
        if (r.get("type") or "").lower() not in D.PICTYPES: E(f"pictures.csv row {n}: type must be one of {', '.join(sorted(D.PICTYPES))}")
        if len(r.get("text", "")) > 320: W(f"pictures.csv row {n}: text is {len(r['text'])} characters; keep it under 320")
        if (r.get("type") or "").lower() == "war" and r.get("war") and r["war"] not in wars: E(f"pictures.csv row {n}: war '{r['war']}' unknown")
    for n, r in enumerate(T.relatives, 2):
        if r.get("id") in T.by: E(f"relatives.csv row {n}: id '{r['id']}' is also in people.csv")
        if not any(x in T.by for x in D.split(r.get("parents"))): E(f"relatives.csv row {n}: parents must list the id of at least one person in people.csv")
        for s in D.split(r.get("sources")):
            if s not in src_keys: E(f"relatives.csv row {n}: source '{s}' is not in sources.csv")
    used = {s for p in T.people for s in D.split(p.get("sources"))} | {s for r in T.relatives for s in D.split(r.get("sources"))}
    unused = [k for k in src_keys if k not in used]
    if len(unused) > 0: W(f"{len(unused)} sources in sources.csv are not cited by anyone (fine, but check): " + ", ".join(sorted(unused)[:6]))
    inbox = [f for f in os.listdir(os.path.join(D.ROOT, "inbox")) if not f.startswith(".") and f.lower() not in ("readme.md", "done")] if os.path.isdir(os.path.join(D.ROOT, "inbox")) else []
    if inbox: W(f"inbox/ has {len(inbox)} file(s) waiting: {', '.join(inbox[:5])} (see AGENTS.md, 'Working the inbox')")

    # ---- summary ----
    direct = [p for p in T.people if p["id"] in gen and p["id"] != T.root]
    lv = Counter(T.status(p) for p in direct)
    chain_ok = solid_chain(T, gen)
    print(f"{len(T.people)} people (root {T.root}), {len(direct)} ancestors: "
          f"{lv['high']} Confirmed, {lv['good']} Solid, {lv['partial']} Not yet proven, {lv['lead']} Lead. "
          f"Solid all the way down to {D.first(T.by.get(T.root, {'name': 'root'}))}: {chain_ok}.")
    for w in warns: print("WARNING:", w)
    for e in errs: print("ERROR:", e)
    print(f"{len(errs)} errors, {len(warns)} warnings." + (" Fix the errors before you commit." if errs else " OK to commit."))
    return 1 if errs else 0


def solid_chain(T, gen):
    """How many ancestors are Solid or Confirmed with every link between them and the root Solid or Confirmed too."""
    ok, n = {T.root: True}, 0
    for i in sorted(gen, key=gen.get):
        if i == T.root: continue
        child = next((p["id"] for p in T.people if i in (p.get("father"), p.get("mother")) and p["id"] in gen and gen[p["id"]] == gen[i] - 1), None)
        ok[i] = bool(child and ok.get(child) and T.status(T.by[i]) in ("high", "good"))
        n += ok[i]
    return n


def add_missing_places():
    T = D.Tree()
    have = {D.place_name(r["name"]).lower() for r in T.places if r.get("name")}
    rows, added = list(T.places), 0
    names = [p.get(f) for p in T.people for f in ("born_place", "died_place")] + [e.get("place") for e in T.events]
    for nm in names:
        nm = D.place_name(nm)
        if nm and nm.lower() not in have:
            rows.append({"name": nm}); have.add(nm.lower()); added += 1
    if added: D.write("places", rows)
    return added


if __name__ == "__main__":
    sys.exit(main())
