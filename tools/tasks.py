#!/usr/bin/env python3
"""The research to-do list: research/tasks.csv, ranked so the next task is always the most useful one.

    python3 tools/tasks.py              # rebuild the list from the tree and show the top 12 open tasks
    python3 tools/tasks.py --all        # show every open task
    python3 tools/tasks.py --claim prove:jamesA --by "Claude"   # mark a task as yours while you work on it (lapses after 3 days)

The list is rebuilt from data/ every time, so a task disappears by itself once the tree no longer needs it
(the link is proven, the picture is on the card, the parent is found). What carries over from the last run:
who claimed a task, and any finding logged in research/findings.csv. A task whose last finding was
"nothing found" sinks to the bottom for 60 days, so nobody repeats the same search next week, then comes back.

Kinds of task, most valuable first:
  prove     A parent link next to the proven line that is still a Lead or Not yet proven. Proving it makes
            this person, and every proven ancestor above them, Solid all the way down to the root.
  picture   A Solid ancestor whose card has no picture of a record yet (census page, will, certificate ...).
  parents   A proven ancestor with a missing father or mother: find the next generation.
  military  A proven man of fighting age during a war, with nothing yet on his service either way.
  story     A proven ancestor whose card story is still thin.
  place     A place on the map that is only placed at state or country level.
"""
import argparse, csv, datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402

TASKS = os.path.join(D.ROOT, "research", "tasks.csv")
FINDINGS = os.path.join(D.ROOT, "research", "findings.csv")
COLS = ["rank", "task", "kind", "person", "name", "what", "why", "status", "claimed_by", "claimed_on", "last_result", "last_tried"]
FCOLS = ["date", "task", "person", "agent", "result", "summary", "sources", "files", "applied"]
RETRY_DAYS = 60


def read(p):
    if not os.path.exists(p): return []
    return list(csv.DictReader(open(p, encoding="utf-8-sig", newline="")))


def write(p, rows, cols):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for r in rows: w.writerow({k: r.get(k, "") for k in cols})


def build():
    T = D.Tree()
    if not T.people or T.root not in T.by: return []
    gen = T.generations()
    lvl = {i: T.status(T.by[i]) for i in gen}
    ok = lambda i: lvl.get(i) in ("high", "good")
    chain = {T.root: True}
    childof = {}
    for p in T.people:
        for k in ("father", "mother"):
            if p.get(k) in gen and p["id"] in gen and gen[p[k]] == gen[p["id"]] + 1: childof.setdefault(p[k], p["id"])
    for i in sorted(gen, key=gen.get):
        if i != T.root: chain[i] = bool(chain.get(childof.get(i)) and ok(i))
    rel = lambda i: relword(gen[i], T.by[i].get("sex"))
    nm = lambda i: T.by[i]["name"]
    byy = T.birth_years()
    out = []

    def add(kind, i, what, why, score):
        out.append({"task": f"{kind}:{i}", "kind": kind, "person": i, "name": nm(i), "what": what, "why": why, "_s": score})

    # prove: an unproven link whose child is proven all the way down
    def above(i):   # how many ancestors above i are already Solid or Confirmed on their own links (unbroken)
        n, q = 0, [T.by[i].get("father"), T.by[i].get("mother")]
        while q:
            x = q.pop()
            if x in gen and ok(x): n += 1; q += [T.by[x].get("father"), T.by[x].get("mother")]
        return n
    for i in gen:
        if i == T.root or chain[i] or not chain.get(childof.get(i)): continue
        c = childof[i]; gain = 1 + above(i)
        st = D.STATUS_WORD[lvl[i]]
        add("prove", i, f"Prove that {nm(i)} was the {'father' if T.by[i].get('sex') == 'm' else 'mother' if T.by[i].get('sex') == 'f' else 'parent'} of {nm(c)}",
            f"{rel(i)}; now {st}. Proving it makes {gain} {'ancestor' if gain == 1 else 'ancestors'} Solid all the way down.", 1000 + 100 * gain - gen[i])
    pics = {}
    for r in T.pictures:
        if (r.get("type") or "").lower() == "record": pics[r.get("person")] = pics.get(r.get("person"), 0) + 1
    for i in gen:
        if i == T.root or not chain[i] or T.is_living(T.by[i], byy): continue
        if not pics.get(i):
            add("picture", i, f"Find a picture of a record that proves {nm(i)}'s link (census page, will, certificate, register)",
                f"{rel(i)}; proven, but no record picture on the card yet.", 740 - 10 * gen[i])
    for i in gen:
        if not chain[i]: continue
        p = T.by[i]
        miss = [w for w, k in (("father", "father"), ("mother", "mother")) if not (p.get(k) and p[k] in T.by)]
        y = byy.get(i) or 0
        if miss and (not y or y >= 1600) and i != T.root:
            add("parents", i, f"Find {nm(i)}'s {' and '.join(miss)}",
                f"{rel(i)}, proven; the line stops here.", 760 - 10 * gen[i])
    wars = json.load(open(os.path.join(D.ROOT, "site", "wars.json"), encoding="utf-8"))["wars"]
    served = {m.get("person") for m in T.military}
    for i in gen:
        p = T.by[i]
        if not chain[i] or i in served or (p.get("sex") or "").lower() != "m" or i == T.root or T.is_living(p, byy): continue
        y = byy.get(i)
        if not y: continue
        hits = [w["name"] for w in wars if any(16 <= int(yr) - y <= 45 for yr in (w["years"][:4], w["years"][-4:]))]
        if hits:
            the = lambda w: w if w.startswith(("World War", "King")) else "the " + w
            add("military", i, f"Check whether {nm(i)} served in {' or '.join(the(w) for w in hits[:2])}",
                f"{rel(i)}, born about {y}: of age for {', '.join(hits)}. Record either way (service or no service found).", 500 - gen[i])
    for i in gen:
        if not chain[i] or i == T.root or T.is_living(T.by[i], byy): continue
        if len(T.by[i].get("story", "")) < 250:
            add("story", i, f"Write {nm(i)}'s story from records: where they lived, work, family, church, land, an obituary or county history",
                f"{rel(i)}, proven, but the card's story is short.", 300 - gen[i])
    weak = [r for r in T.places if (r.get("precision") or "") in ("state", "country", "region", "") and not D.yes(r.get("checked"))]
    used = {D.place_name(x).lower() for p in T.people for x in (p.get("born_place"), p.get("died_place")) if x} | {D.place_name(e.get("place")).lower() for e in T.events}
    for r in weak:
        if D.place_name(r["name"]).lower() in used:
            out.append({"task": "place:" + D.slug(r["name"]), "kind": "place", "person": "", "name": r["name"],
                        "what": f"Give '{r['name']}' an exact map position in data/places.csv (lat, lon, checked = yes)",
                        "why": f"It is only placed at {r.get('precision') or 'no'} level.", "_s": 100})
    return out


def relword(g, sex):
    w = ("father", "grandfather") if (sex or "").lower() == "m" else ("mother", "grandmother") if (sex or "").lower() == "f" else ("parent", "grandparent")
    if g == 0: return "The root person"
    if g == 1: return w[0].capitalize()
    if g == 2: return w[1].capitalize()
    if g == 3: return "Great-" + w[1]
    n = g - 2
    o = str(n) + ("th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))
    return f"{o} great-{w[1]}"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--all", action="store_true")
    ap.add_argument("--claim"); ap.add_argument("--by", default=""); ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    old = {r["task"]: r for r in read(TASKS)}
    finds = read(FINDINGS)
    if not os.path.exists(FINDINGS): write(FINDINGS, [], FCOLS)
    last = {}
    for f in finds:
        if f.get("task"): last[f["task"]] = f
    today = datetime.date.today()
    rows = build()
    for r in rows:
        o = old.get(r["task"], {})
        r["status"], r["claimed_by"], r["claimed_on"] = o.get("status", "open") or "open", o.get("claimed_by", ""), o.get("claimed_on", "")
        if r["status"] == "done": r["status"] = "open"   # still needed, so not done after all
        if r["status"] == "claimed":   # a claim nobody finished in 3 days lapses
            try: stale = (today - datetime.date.fromisoformat(r["claimed_on"][:10])).days > 3
            except ValueError: stale = True
            if stale: r["status"], r["claimed_by"], r["claimed_on"] = "open", "", ""
        if r["status"] == "tried": r["status"] = "open"   # worked out again below from the findings
        f = last.get(r["task"])
        if f:
            r["last_result"], r["last_tried"] = f.get("result", ""), f.get("date", "")
            try: age = (today - datetime.date.fromisoformat(f.get("date", "")[:10])).days
            except ValueError: age = 0
            if (f.get("result") or "").lower().startswith(("nothing", "not found", "no ")) and age < RETRY_DAYS:
                r["_s"] -= 2000; r["status"] = "tried"
    if a.claim:
        hit = [r for r in rows if r["task"] == a.claim]
        if not hit: sys.exit(f"no open task '{a.claim}'")
        hit[0]["status"], hit[0]["claimed_by"], hit[0]["claimed_on"] = "claimed", a.by or "someone", today.isoformat()
    rows.sort(key=lambda r: -r["_s"])
    for n, r in enumerate(rows, 1): r["rank"] = n
    write(TASKS, rows, COLS)
    if a.quiet: return
    openr = [r for r in rows if r["status"] == "open"]
    print(f"research/tasks.csv: {len(rows)} tasks ({len(openr)} open, {sum(r['status'] == 'claimed' for r in rows)} claimed, "
          f"{sum(r['status'] == 'tried' for r in rows)} recently tried with nothing found).")
    for r in (openr if a.all else openr[:12]):
        print(f"  {r['rank']:>3}. [{r['task']}] {r['what']}\n       {r['why']}")


if __name__ == "__main__":
    main()
