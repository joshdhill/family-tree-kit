#!/usr/bin/env python3
"""Build the password-protected family-tree site from data/ into site_out/.

    SITE_PASSWORD=yourpassword python3 tools/build.py          # the real build (the GitHub Action does this)
    python3 tools/build.py --preview                           # local look: password "preview", plus an unencrypted copy

Everything the family sees is encrypted (AES-GCM, key from the password with PBKDF2), so the public site repo
holds only scrambled data. Pictures are encrypted one by one into site_out/pics/.
"""
import base64, hashlib, hmac, io, json, os, re, sys, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402
import places as PLC  # noqa: E402

ROOT = D.ROOT
SITE = os.path.join(ROOT, "site")
OUT = os.path.join(ROOT, "site_out")
PICS = os.path.join(D.DATA, "pictures")
ITER = 210000


def warn(*a):
    print("warning:", *a)


def fmt_year(y):
    return str(int(y)) if float(y).is_integer() else str(round(float(y), 3))


def build_payload(T, quiet=False):
    """Turn data/ into the site's data (the same shape the site template has always read)."""
    site = T.site
    gen = T.generations()
    if T.root not in T.by:
        raise SystemExit(f"error: the root person '{T.root}' (site.json \"root\") is not in data/people.csv")
    by_years = T.birth_years()
    line_of, LINES, order = T.lines()
    living_mode = (site.get("living") or "names").lower()
    sources = {r["key"]: [r.get("title") or r["key"]] + ([r["url"]] if r.get("url") else []) for r in T.sources if r.get("key")}
    living = set()
    people = []
    for p in T.people:
        i = p.get("id")
        if not i: continue
        if i not in gen:
            warn(f"{i} ({p.get('name')}) is not an ancestor of {T.root}; left off the site (move them to relatives.csv)"); continue
        liv = T.is_living(p, by_years)
        if liv: living.add(i)
        q = {"id": i, "n": p["name"], "sh": D.short_name(p), "s": (p.get("sex") or "").lower()[:1] or "m",
             "line": line_of.get(i, "core"), "by": by_years.get(i) or 0, "y": D.years(p, liv), "conf": T.status(p)}
        for k, col in (("f", "father"), ("m", "mother")):
            if p.get(col) and p[col] in T.by: q[k] = p[col]
        b = D.joinf(p.get("born_date"), D.place_name(p.get("born_place")))
        d = D.joinf(p.get("died_date"), D.place_name(p.get("died_place")))
        for k, v in (("b", b), ("d", d), ("bur", p.get("buried")), ("mar", p.get("married"))):
            if v: q[k] = v
        tags = [t.split(":")[0].strip().lower() for t in D.split(p.get("tags"))]
        if tags: q["tags"] = tags
        st = D.paragraphs(p.get("story"))
        if st: q["st"] = st
        if p.get("still_to_find"): q["q"] = p["still_to_find"]
        src = D.split(p.get("sources"))
        if src: q["src"] = src
        if p.get("quote"): q["pq"] = {"t": p["quote"], "by": p.get("quote_by") or ""}
        if p.get("adopted"): q["adopt"] = [x[0].lower() for x in D.split(p["adopted"]) if x]
        for k, col in (("bf", "birth_father"), ("bm", "birth_mother")):
            if p.get(col): q[k] = p[col]
        if liv and living_mode != "full":   # a living person shows only as a name and a place in the family
            for k in ("b", "d", "bur", "mar", "st", "q", "src", "pq", "tags"):
                q.pop(k, None)
            q["by"] = (q["by"] // 10 * 10) if q["by"] else THIS_DECADE
        people.append(q)
    ids = {p["id"] for p in people}

    # ---- places and the dated stops on the map ----
    PLACES, GEO, NOTES, keyof = {}, {}, {}, {}

    def pkey(name):
        name = D.place_name(name)
        if not name: return None
        if name.lower() in keyof: return keyof[name.lower()]
        r = T.place(name)
        lat = lon = None
        if r and r.get("lat") and r.get("lon"):
            try: lat, lon = float(r["lat"]), float(r["lon"])
            except ValueError: warn(f"place '{name}' has a bad lat/lon in places.csv")
        if lat is None:
            g = PLC.geocode(name)
            if not g:
                warn(f"no map position for '{name}' (add it to data/places.csv)"); keyof[name.lower()] = None; return None
            lat, lon = g[0], g[1]
        k = D.slug(name); n = 2
        while k in PLACES: k = D.slug(name) + str(n); n += 1
        PLACES[k] = [round(lat, 4), round(lon, 4), name]; keyof[name.lower()] = k
        return k

    def add(pid, y, place, kind, approx, note=""):
        if pid not in ids or y is None: return
        k = pkey(place)
        if not k: return
        y = round(float(y), 3) if (kind == "w" or note) else float(int(y))   # plain years, except wartime moves and dated notes
        GEO.setdefault(pid, []).append([y, k, kind, 1 if approx else 0])
        if note: NOTES[f"{pid}:{fmt_year(y)}"] = note.rstrip(".")

    hide_geo = living if living_mode != "full" else set()
    for p in T.people:
        i = p.get("id")
        if i not in ids or i in hide_geo: continue
        if p.get("born_place"):
            y = D.decimal_year(p.get("born_date")) or by_years.get(i)
            add(i, y, p["born_place"], "b", D.is_approx(p.get("born_date")) or not D.year_of(p.get("born_date")))
        if p.get("died_place") and D.decimal_year(p.get("died_date")):
            add(i, D.decimal_year(p["died_date"]), p["died_place"], "d", D.is_approx(p.get("died_date")))
    for e in T.events:
        i = e.get("person")
        if i in hide_geo: continue
        kind = D.WHAT.get((e.get("what") or "lived").strip().lower(), "r")
        add(i, D.decimal_year(e.get("date")), e.get("place"), kind, D.yes(e.get("approx")) or D.is_approx(e.get("date")), e.get("note") or "")
    for i in GEO:
        GEO[i].sort(key=lambda e: e[0])

    # ---- military, stories, news, relatives ----
    wars = json.load(open(os.path.join(SITE, "wars.json"), encoding="utf-8"))
    wars_all = wars["wars"] + (site.get("extra_wars") or [])
    wkeys = {w["key"] for w in wars_all}
    MIL = {"wars": wars_all, "served": [], "possible": [], "draft": [], "kin": []}
    proofw = {"record": "record", "records": "record", "family": "family", "family history": "family"}
    vet_note = {}
    for m in T.military:
        if m.get("person") not in ids or m.get("person") in living and living_mode != "full": continue
        lst = (m.get("list") or "served").strip().lower()
        lst = "possible" if lst.startswith("poss") else "draft" if lst.startswith("draft") else "served"
        if lst != "draft" and m.get("war") not in wkeys:
            warn(f"military.csv: unknown war '{m.get('war')}' for {m.get('person')}"); continue
        e = {"id": m["person"], "war": m.get("war", ""), "role": m.get("role", ""), "unit": m.get("unit", ""),
             "side": m.get("side", ""), "text": m.get("text", ""), "proof": proofw.get((m.get("proof") or "").lower(), "reported")}
        MIL[lst].append(e)
        if lst == "served":
            wn = next(w["name"] for w in wars_all if w["key"] == e["war"])
            vet_note.setdefault(e["id"], "; ".join(x for x in (wn, e["role"]) if x))
    served = [w for w in wars_all if any(e["war"] == w["key"] for e in MIL["served"])]
    if served:
        MIL["span"] = f"from the {served[0]['name']} in {served[0]['years'][:4]} to the {served[-1]['name']}" if len(served) > 1 else served[0]["name"]
    for p in people:   # everyone who served wears the badge
        if any(e["id"] == p["id"] for e in MIL["served"]) and "vet" not in p.get("tags", []) and p["id"] not in living:
            p.setdefault("tags", []).append("vet")
    FNOTES = {"vet": vet_note}
    for p in T.people:
        for t in D.split(p.get("tags")):
            if ":" in t:
                k, note = t.split(":", 1)
                FNOTES.setdefault(k.strip().lower(), {})[p["id"]] = note.strip()
    STORIES = [{"id": s["person"], "date": s.get("date", ""), "title": s.get("title", ""), "text": s.get("text", "")}
               for s in T.stories if s.get("person") in ids and s.get("person") not in living]
    NEWS = []
    for n, r in enumerate(T.news):
        dt = r.get("date", "")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dt):
            warn(f"news.csv row {n + 2}: date must look like 2026-12-15"); continue
        x = {"date": dt, "rev": n + 1, "title": r.get("title", ""), "text": r.get("text", "")}
        if r.get("person") in ids: x["id"] = r["person"]
        NEWS.append(x)
    REL = []
    for r in T.relatives:
        of = [x for x in D.split(r.get("parents")) if x in ids]
        if not r.get("id") or not of:
            warn(f"relatives.csv: {r.get('id') or r.get('name')} has no parent on the tree; left off"); continue
        if r["id"] in ids:
            warn(f"relatives.csv: id {r['id']} is also in people.csv; left off"); continue
        liv = D.yes(r.get("living")) or (not r.get("died") and (D.year_of(r.get("born")) or 0) > D.THIS_YEAR - 100)
        x = {"id": r["id"], "n": r["name"], "s": (r.get("sex") or "m").lower()[:1], "of": of,
             "y": "Living" if liv else D.years({"born_date": r.get("born"), "died_date": r.get("died")}, False)}
        if D.yes(r.get("half")): x["half"] = True
        if not liv or living_mode == "full":
            for k, col in (("b", "born"), ("d", "died"), ("bur", "buried"), ("mar", "married")):
                if r.get(col): x[k] = r[col]
            if D.paragraphs(r.get("story")): x["st"] = D.paragraphs(r.get("story"))
            if D.split(r.get("sources")): x["src"] = [k for k in D.split(r.get("sources")) if k in sources]
            if D.split(r.get("tags")): x["tags"] = [t.split(":")[0].strip().lower() for t in D.split(r.get("tags"))]
        REL.append(x)

    home = site.get("home") or guess_home(T, people)
    siteblk = {"home": home, "order": order, "start": order[0] if order else "core", "emph": ["war", "sea"],
               "sides": T.sides(), "warCards": site.get("war_cards", True) is not False,
               "warShade": site.get("war_shading", True) is not False}
    payload = {"people": people, "sources": sources, "lines": LINES, "places": PLACES, "geo": GEO,
               "living": sorted(living), "root": T.root, "site": siteblk, "notes": NOTES, "fnotes": FNOTES,
               "soc": {}, "stories": STORIES, "news": NEWS, "military": MIL if served or MIL["possible"] else None,
               "built": datetime.date.today().strftime("%-d %b %Y"), "rel": REL, "lore": []}
    return payload, wars, living


THIS_DECADE = datetime.date.today().year // 10 * 10


def guess_home(T, people):
    """The state or country most of the recent generations lived in (for the 'Came to ...' filter)."""
    from collections import Counter
    gen, c = T.generations(), Counter()
    for p in T.people:
        if gen.get(p["id"], 9) <= 3:
            for f in ("born_place", "died_place"):
                if p.get(f): c[D.place_name(p[f]).split(",")[-1].strip()] += 1
    if not c:
        for p in T.people:
            for f in ("born_place", "died_place"):
                if p.get(f): c[D.place_name(p[f]).split(",")[-1].strip()] += 1
    return c.most_common(1)[0][0] if c else "America"


# ---------------- pictures ----------------
def pic_keys(password, storekey):
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    k = PBKDF2HMAC(algorithm=hashes.SHA256(), length=64, salt=("pictures:" + storekey).encode(), iterations=ITER).derive(password.encode())
    return k[:32], k[32:]


def seal(keys, blob):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    ek, mk = keys
    iv = hmac.new(mk, blob, hashlib.sha256).digest()[:12]
    return iv.hex()[:16], iv + AESGCM(ek).encrypt(iv, blob, None)


def prepare_image(path, longest):
    """Any common image -> webp no bigger than `longest` pixels on its long side. Returns (bytes, w, h)."""
    from PIL import Image, ImageOps
    cache = os.path.join(ROOT, ".cache", "pics")
    st = os.stat(path)
    tag = hashlib.sha1(f"{path}|{st.st_size}|{st.st_mtime_ns}|{longest}".encode()).hexdigest()[:20]
    cp = os.path.join(cache, tag + ".webp")
    if os.path.exists(cp + ".json"):
        w, h = json.load(open(cp + ".json"))
        return open(cp, "rb").read(), w, h
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    if im.mode not in ("RGB", "L"): im = im.convert("RGB")
    im.thumbnail((longest, longest), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=82, method=4)
    os.makedirs(cache, exist_ok=True)
    open(cp, "wb").write(buf.getvalue()); json.dump(im.size, open(cp + ".json", "w"))
    return buf.getvalue(), im.size[0], im.size[1]


def load_pictures(T, ids, living, keys, files, living_mode):
    plates, scenes = {}, {}
    kinds = {"record": "doc", "war": "war"}
    for n, r in enumerate(T.pictures):
        f, pid = r.get("file", ""), r.get("person", "")
        fp = os.path.join(PICS, f)
        if not f or not os.path.exists(fp):
            warn(f"pictures.csv row {n + 2}: file data/pictures/{f} not found"); continue
        if pid not in ids:
            warn(f"pictures.csv row {n + 2}: person '{pid}' not on the tree"); continue
        if pid in living and living_mode != "full":
            warn(f"pictures.csv row {n + 2}: {pid} is living; picture left off"); continue
        typ = (r.get("type") or "record").strip().lower()
        try:
            blob, w, h = prepare_image(fp, 1400 if typ == "portrait" else 2200)
        except Exception as e:  # noqa: BLE001
            warn(f"pictures.csv row {n + 2}: can't read {f} ({e})"); continue
        name, sealed = seal(keys, blob); files[name] = sealed
        if typ == "portrait" and pid not in plates:
            plates[pid] = {"f": name, "cap": r.get("caption") or "Family photograph", "w": w, "h": h}
            continue
        key = "p" + str(n + 1)
        s = {"id": pid, "title": r.get("title") or f, "where": r.get("where") or "", "text": r.get("text") or "",
             "cap": r.get("caption") or "", "w": w, "h": h, "f": name}
        if kinds.get(typ): s["kind"] = kinds[typ]
        if typ == "war" and r.get("war"): s["war"] = r["war"]
        also = [x for x in D.split(r.get("also")) if x in ids and x not in living]
        if also: s["also"] = also
        if D.yes(r.get("keep")): s["keep"] = True
        yr = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", s["where"])
        if yr: s["yr"] = int(yr.group(1))
        scenes[key] = s
    return plates, scenes


def load_warcards(wars, keys, files, on, used):
    out = {}
    if not on: return out
    for k, v in wars.get("cards", {}).items():
        if k not in used: continue
        fp = os.path.join(SITE, "warcards", v["file"])
        if os.path.exists(fp):
            name, blob = seal(keys, open(fp, "rb").read()); files[name] = blob
            out[k] = {"f": name, "cap": v["cap"]}
    return out


WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
         "eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four twenty-five").split()


def tagline(tpl, people, root):
    byid = {p["id"]: p for p in people}
    depth, todo = {root: 0}, [root]
    while todo:
        i = todo.pop(0)
        for par in (byid.get(i, {}).get("f"), byid.get(i, {}).get("m")):
            if par in byid and par not in depth: depth[par] = depth[i] + 1; todo.append(par)
    gens = max(depth.values()) + 1
    word = WORDS[gens].capitalize() if gens < len(WORDS) else str(gens)
    born = [p["by"] for p in people if p.get("by")]
    century = (min(born) // 100) * 100 if born else 1800
    return tpl.replace("{gens}", word).replace("{century}", str(century))


def main():
    preview = "--preview" in sys.argv
    password = os.environ.get("SITE_PASSWORD", "").strip().lower()
    if preview and not password: password = "preview"
    if not password:
        raise SystemExit("error: set SITE_PASSWORD (or use --preview for a local look with password 'preview')")
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    if not preview and D.weak_password(password):
        print("::warning::The site password is a placeholder or too easy to guess. Ask the owner for a real one (SETUP.md, 'Changing the password').")
    T = D.Tree()
    payload, wars, living = build_payload(T)
    site = T.site
    title = site.get("title") or f"The {D.surname(T.by[T.root]['name'])} family"
    # the browser's "remember me" slot: unique per site, since every site of one GitHub user shares one web address
    storekey = site.get("storage_key") or ("ft_" + D.slug(os.environ.get("SITE_REPO") or title) + "_" + D.slug(T.root))
    keys, files = pic_keys(password, storekey), {}
    ids = {p["id"] for p in payload["people"]}
    payload["plates"], payload["scenes"] = load_pictures(T, ids, living, keys, files, (site.get("living") or "names").lower())
    used = {e["war"] for e in (payload["military"] or {}).get("served", [])}
    payload["warcards"] = load_warcards(wars, keys, files, payload["site"]["warCards"], used)
    payload["pk"] = base64.b64encode(keys[0]).decode() if files else ""
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password.encode())
    ct = AESGCM(key).encrypt(iv, raw, None)
    os.makedirs(os.path.join(OUT, "pics"), exist_ok=True)
    for old in os.listdir(os.path.join(OUT, "pics")): os.remove(os.path.join(OUT, "pics", old))
    for name, blob in files.items(): open(os.path.join(OUT, "pics", name + ".bin"), "wb").write(blob)
    blob = {"v": 1, "it": ITER, "s": base64.b64encode(salt).decode(), "iv": base64.b64encode(iv).decode(), "c": base64.b64encode(ct).decode()}
    tl = tagline(site.get("tagline") or "{gens} generations, back to the {century}s.", payload["people"], T.root)
    tpl = open(os.path.join(SITE, "template.html"), encoding="utf-8").read()
    shade = open(os.path.join(SITE, "war_shade.json"), encoding="utf-8").read()
    out = (tpl.replace("__PAYLOAD__", json.dumps(blob)).replace("__TITLE__", title).replace("__TAGLINE__", tl)
           .replace("__WARSHADE__", shade).replace("__STOREKEY__", storekey))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(out)
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    os.makedirs(os.path.join(ROOT, ".cache"), exist_ok=True)
    if preview:   # an unencrypted copy for local checks only; never published (site_out/ is in .gitignore)
        open(os.path.join(ROOT, ".cache", "payload.json"), "w", encoding="utf-8").write(raw.decode())
    print(f"built site_out/index.html: {len(payload['people'])} people, {len(payload['geo'])} on the map, "
          f"{len(payload['places'])} places, {len(payload['plates'])} portraits, {len(payload['scenes'])} pictures, "
          f"{len(files)} files, page {len(out) // 1024} KB")


if __name__ == "__main__":
    main()
