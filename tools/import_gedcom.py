#!/usr/bin/env python3
"""Turn a GEDCOM file (from Ancestry, FamilySearch partner software, RootsMagic, MyHeritage ...) into data/*.csv.

    python3 tools/import_gedcom.py inbox/mytree.ged --list            # show who is in it, to pick the root person
    python3 tools/import_gedcom.py inbox/mytree.ged --root "John Smith 1985"
    python3 tools/import_gedcom.py inbox/mytree.ged --root @I123@ --merge   # add only people not already in data/

Only the root person and their direct ancestors go into people.csv (the site is a pedigree: parents, grandparents
and up). Brothers, sisters and cousins are left out; add any with a story worth telling to relatives.csv by hand.

Every imported parent link starts as a "Lead", because an online tree is not proof. The root's parents start as
"Confirmed" (family knowledge). The research loop in AGENTS.md raises links to Solid as records are found.
"""
import argparse, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402
import places as PLC  # noqa: E402


def parse(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try: text = raw.decode(enc); break
        except UnicodeDecodeError: continue
    recs, stack = {}, []
    for line in text.splitlines():
        m = re.match(r"\s*(\d+)\s+(@[^@]+@\s+)?(\S+)\s?(.*)$", line)
        if not m: continue
        lvl, xref, tag, val = int(m.group(1)), (m.group(2) or "").strip(), m.group(3).upper(), m.group(4)
        node = {"tag": tag, "val": val, "kids": [], "xref": xref}
        if lvl == 0:
            stack = [node]
            if xref: recs[xref] = node
            continue
        stack = stack[:lvl]
        if not stack: continue
        if tag in ("CONT", "CONC"):
            stack[-1]["val"] += ("\n" if tag == "CONT" else "") + val; continue
        stack[-1]["kids"].append(node); stack.append(node)
    return recs


def kids(n, tag): return [k for k in n["kids"] if k["tag"] == tag]
def one(n, tag, default=""):
    k = kids(n, tag); return k[0]["val"].strip() if k else default


def name_of(n):
    nm = one(n, "NAME")
    nm = re.sub(r"\s+", " ", nm.replace("/", " ")).strip()
    return nm or "Unknown"


GED_MONTH = {"JAN": "Jan", "FEB": "Feb", "MAR": "Mar", "APR": "Apr", "MAY": "May", "JUN": "Jun", "JUL": "Jul",
             "AUG": "Aug", "SEP": "Sep", "OCT": "Oct", "NOV": "Nov", "DEC": "Dec"}


def date_of(s):
    s = (s or "").strip()
    s = re.sub(r"\b(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\b", lambda m: GED_MONTH[m.group(1).upper()], s, flags=re.I)
    s = re.sub(r"^ABT\.?\s+|^ABOUT\s+|^EST\.?\s+|^CAL\.?\s+", "about ", s, flags=re.I)
    s = re.sub(r"^BEF\.?\s+", "before ", s, flags=re.I)
    s = re.sub(r"^AFT\.?\s+", "after ", s, flags=re.I)
    s = re.sub(r"^BET\.?\s+(.+?)\s+AND\s+(.+)$", r"between \1 and \2", s, flags=re.I)
    return s


def place_of(s):
    """Ancestry-style 'Goodrich, Polk, Texas, USA' -> 'Goodrich, Polk Co., Texas' (the county gets its 'Co.')."""
    s = D.place_name(s)
    parts = [p.strip() for p in s.split(",") if p.strip()]
    if 2 <= len(parts) <= 3:
        G = PLC.load(); sc = G["st"].get(PLC.plain(parts[-1]))
        if sc:
            ci = len(parts) - 2   # GEDCOM places run town, county, state: the part before the state is the county
            c = PLC.plain(parts[ci])
            if not re.search(r"\b(co|county|parish)\.?$", c) and (c, sc) in G["county"]:
                parts[ci] = parts[ci] + (" Parish" if sc == "LA" else " Co.")
    return ", ".join(parts)


def event(n, tag):
    e = kids(n, tag)
    if not e: return "", ""
    return date_of(one(e[0], "DATE")), place_of(one(e[0], "PLAC"))


def make_id(name, year, used):
    w = re.sub(r"[^A-Za-z ]", "", D.unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()).split()
    w = [x for x in w if x.lower() not in ("jr", "sr", "ii", "iii", "iv", "dr", "rev", "mr", "mrs")]   # suffixes and titles are not surnames
    base = (w[0].lower() + "".join(x.title() for x in w[-1:]) if w else "person") + (str(year) if year else "")
    i, n = base, 2
    while i in used: i = f"{base}_{n}"; n += 1
    used.add(i); return i


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ged"); ap.add_argument("--root", help="the person the tree is about: their @I..@ id, or 'Name Year'")
    ap.add_argument("--list", action="store_true", help="list people with the most ancestors, to pick the root")
    ap.add_argument("--merge", action="store_true", help="keep data/ and add only people not already there")
    ap.add_argument("--replace", action="store_true", help="overwrite data/people.csv even if it has people")
    a = ap.parse_args()
    recs = parse(a.ged)
    indi = {x: r for x, r in recs.items() if r["tag"] == "INDI"}
    fam = {x: r for x, r in recs.items() if r["tag"] == "FAM"}
    sour = {x: r for x, r in recs.items() if r["tag"] == "SOUR"}

    def parents(x):
        for fc in kids(indi[x], "FAMC"):
            f = fam.get(fc["val"].strip())
            if not f: continue
            ped = one(fc, "PEDI").lower()
            if ped and ped not in ("birth", ""): continue
            return one(f, "HUSB") or None, one(f, "WIFE") or None, f
        return None, None, None

    def ancestors(x):
        seen, q = set(), [x]
        while q:
            y = q.pop()
            if y in seen or y not in indi: continue
            seen.add(y); fa, mo, _ = parents(y); q += [z for z in (fa, mo) if z]
        return seen

    if a.list or not a.root:
        cand = sorted(indi, key=lambda x: -len(ancestors(x)))[:12]
        print("People with the most ancestors in this file (pick one with --root):")
        for x in cand:
            print(f"  {x}  {name_of(indi[x])}  b. {D.year_of(event(indi[x], 'BIRT')[0]) or '?'}  ({len(ancestors(x)) - 1} ancestors)")
        if not a.root: return
    have = D.read("people")
    def nkeys(name, year):
        w = name.lower().split()
        return [(" ".join(w), year)] + ([(w[0] + " " + w[-1], year)] if len(w) > 2 else [])
    existing = {}
    for p in have:
        for k in nkeys(p["name"], D.year_of(p.get("born_date"))): existing.setdefault(k, p["id"])
    def match(x):
        n = indi[x]
        for k in nkeys(name_of(n), D.year_of(event(n, "BIRT")[0])):
            if k in existing: return existing[k]
    root = a.root.strip()
    if root.lower() == "auto" and a.merge:   # adding to a tree: start from someone already in it
        hits = [x for x in indi if match(x)]
        if not hits:
            raise SystemExit("error: nobody in this GEDCOM matches anyone already in data/people.csv (same name and birth year). "
                             "An agent should look at it: python3 tools/import_gedcom.py FILE --list")
        root = max(hits, key=lambda x: len(ancestors(x)))
        print(f"adding the ancestors of {name_of(indi[root])}, who is already in the tree as {match(root)}")
    elif root.lower() == "auto":   # the person with the most ancestors is nearly always the home person
        root = max(indi, key=lambda x: len(ancestors(x)))
        print(f"root (auto): {root} {name_of(indi[root])}; if that is wrong, rerun with --replace --root")
    if root not in indi:
        want = root.lower(); yr = D.year_of(root); nm = re.sub(r"\d{4}", "", want).strip()
        hits = [x for x in indi if nm in name_of(indi[x]).lower() and (not yr or D.year_of(event(indi[x], "BIRT")[0]) == yr)]
        if len(hits) != 1:
            raise SystemExit(f"error: --root '{a.root}' matches {len(hits)} people; use --list and give the @I..@ id")
        root = hits[0]

    if have and not (a.merge or a.replace):
        raise SystemExit("error: data/people.csv already has people. Use --merge to add new ones, or --replace to start over.")
    if not a.merge: have, existing = [], {}
    used = {p["id"] for p in have}

    # the pedigree, root first, generation by generation
    order, gen, q = [], {root: 0}, [root]
    for x in q:
        order.append(x); fa, mo, _ = parents(x)
        for y in (fa, mo):
            if y and y in indi and y not in gen: gen[y] = gen[x] + 1; q.append(y)
    ids = {}
    for x in order:
        n = indi[x]
        ids[x] = match(x) or make_id(name_of(n), D.year_of(event(n, "BIRT")[0]), used)

    sources = list(D.read("sources")) if a.merge else []
    known_src = {s["title"]: s["key"] for s in sources}
    def cite(node):
        out = []
        for c in kids(node, "SOUR"):
            s = sour.get(c["val"].strip())
            title = (one(s, "TITL") or one(s, "ABBR") or "Source") if s else c["val"].strip()
            page = one(c, "PAGE")
            t = f"{title}: {page}" if page else title
            t = re.sub(r"\s+", " ", t)[:300]
            url = ""
            if s:
                for k in ("WWW", "_LINK", "URL"):
                    if one(s, k): url = one(s, k)
            m = re.search(r"https?://\S+", page or "")
            if m: url = m.group(0)
            if t not in known_src:
                k = f"s{len(sources) + 1}"
                while any(r["key"] == k for r in sources): k += "x"
                sources.append({"key": k, "title": t, "url": url, "note": "from GEDCOM import"}); known_src[t] = k
            out.append(known_src[t])
        return out

    people, events = [], (D.read("events") if a.merge else [])
    new = 0
    for x in order:
        n = indi[x]; i = ids[x]
        fa, mo, f = parents(x)
        if a.merge and i in {p["id"] for p in have}:   # someone already in the tree: only fill in missing parents
            ex = next(p for p in have if p["id"] == i)
            for col, y in (("father", fa), ("mother", mo)):
                if not ex.get(col) and y in gen: ex[col] = ids[y]
            continue
        bd, bp = event(n, "BIRT")
        if not bd and not bp: bd, bp = event(n, "CHR")
        dd, dp = event(n, "DEAT")
        if not dd and not dp: dd, dp = event(n, "BURI")[0], ""
        bur = event(n, "BURI")[1]
        src = []
        for t in ("NAME", "BIRT", "CHR", "DEAT", "BURI"):
            for e in kids(n, t): src += cite(e)
        src += cite(n)
        mar = ""
        child = next((y for y in order if parents(y)[0] == x or parents(y)[1] == x), None)
        if child:
            cf = parents(child)[2]
            if cf:
                sp = one(cf, "WIFE") if one(cf, "HUSB") == x else one(cf, "HUSB")
                md, mp = event(cf, "MARR")
                for e in kids(cf, "MARR"): src += cite(e)
                mar = D.joinf(name_of(indi[sp]) if sp in indi else "", md, mp)
        for t in ("RESI", "CENS"):
            for e in kids(n, t):
                d0, p0 = date_of(one(e, "DATE")), place_of(one(e, "PLAC"))
                if D.year_of(d0) and p0:
                    events.append({"person": i, "date": d0, "place": p0, "what": "lived", "approx": "", "note": ""})
        for e in kids(n, "EVEN") + kids(n, "_MILT") + kids(n, "_MIL"):
            ty = one(e, "TYPE").lower()
            if e["tag"].startswith("_MIL") or "milit" in ty:
                d0, p0 = date_of(one(e, "DATE")), place_of(one(e, "PLAC"))
                if D.year_of(d0) and p0:
                    events.append({"person": i, "date": d0, "place": p0, "what": "war", "approx": "", "note": ""})
        g = gen[x]
        people.append({
            "id": i, "name": name_of(n), "sex": one(n, "SEX").lower()[:1],
            "father": ids.get(fa, "") if fa in gen else "", "mother": ids.get(mo, "") if mo in gen else "",
            "status": "Confirmed" if g <= 1 else "Lead",
            "born_date": bd, "born_place": bp, "died_date": dd, "died_place": dp, "buried": bur, "married": mar,
            "sources": "; ".join(dict.fromkeys(src + (["family"] if g <= 1 else []))),
            "story": "", "still_to_find": "",
        })
        new += 1
    if any("family" in p["sources"] for p in people) and "family" not in known_src.values():
        sources.append({"key": "family", "title": "Family knowledge", "url": "", "note": ""})

    out = (have + people) if a.merge else people
    D.write("people", out); D.write("sources", sources); D.write("events", events)
    pl = {D.place_name(r["name"]).lower(): r for r in D.read("places")}
    for p in out:
        for f in ("born_place", "died_place"):
            if p.get(f) and p[f].lower() not in pl: pl[p[f].lower()] = {"name": p[f]}
    for e in events:
        if e.get("place") and e["place"].lower() not in pl: pl[e["place"].lower()] = {"name": e["place"]}
    D.write("places", list(pl.values()))
    filled, missing = PLC.fill(quiet=True)
    s = D.site()
    if (not s.get("root") or s.get("root") not in {p["id"] for p in out}) and not a.merge or a.replace:
        s["root"] = ids[root]
        import json
        json.dump(s, open(os.path.join(D.DATA, "site.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"imported {new} people ({len(order)} in the pedigree of {name_of(indi[root])}), {len(sources)} sources, "
          f"{len(events)} events; placed {filled} places on the map" + (f", {len(missing)} still need lat/lon" if missing else ""))
    print("Root person:", ids[root], "- next: python3 tools/check.py")


if __name__ == "__main__":
    main()
