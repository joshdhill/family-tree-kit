"""Read and write the tree's data files (data/*.csv and data/site.json), and turn them into what the site needs.

Every other tool imports this. The column lists below are the single source of truth for the file formats;
DATA.md explains each column in plain words.
"""
import csv, datetime, json, os, re, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("FT_DATA") or os.path.join(ROOT, "data")   # FT_DATA=examples/sample to try the example tree

COLUMNS = {
    "people": ["id", "name", "short", "sex", "father", "mother", "status", "born_date", "born_place", "died_date",
               "died_place", "buried", "married", "living", "line", "tags", "story", "still_to_find", "sources",
               "quote", "quote_by", "adopted", "birth_father", "birth_mother"],
    "relatives": ["id", "name", "sex", "parents", "half", "born", "died", "buried", "married", "tags", "story", "sources"],
    "sources": ["key", "title", "url", "note"],
    "places": ["name", "lat", "lon", "precision", "checked", "note"],
    "events": ["person", "date", "place", "what", "approx", "note"],
    "military": ["person", "war", "list", "role", "unit", "side", "text", "proof"],
    "stories": ["person", "date", "title", "text"],
    "news": ["date", "person", "title", "text"],
    "pictures": ["file", "person", "type", "title", "where", "text", "caption", "also", "war", "keep"],
}

STATUS = {"confirmed": "high", "solid": "good", "not yet proven": "partial", "unproven": "partial",
          "probable": "partial", "possible": "partial", "lead": "lead", "a lead": "lead", "doubtful": "lead",
          "high": "high", "good": "good", "partial": "partial"}
STATUS_WORD = {"high": "Confirmed", "good": "Solid", "partial": "Not yet proven", "lead": "Lead"}
WHAT = {"born": "b", "birth": "b", "b": "b", "lived": "r", "living": "r", "residence": "r", "census": "r", "r": "r",
        "moved": "r", "married": "m", "marriage": "m", "m": "m", "died": "d", "death": "d", "d": "d",
        "war": "w", "served": "w", "service": "w", "battle": "w", "military": "w", "w": "w"}
PICTYPES = {"portrait", "photo", "record", "period", "war"}
PALETTE = ["#2F4F80", "#2C7564", "#B0582F", "#6A4C8A", "#A07A1C", "#A34660", "#587A2A", "#7A5534",
           "#3D6E8F", "#8A5A2B", "#4E6B3A", "#7B3F61", "#5C5F9E", "#9C6B30", "#2E7D7A", "#8E4B4B"]
THIS_YEAR = datetime.date.today().year
YES = ("yes", "y", "true", "1", "x")


def path(name):
    return os.path.join(DATA, name + ".csv")


def read(name, folder=None):
    p = os.path.join(folder, name + ".csv") if folder else path(name)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8-sig", newline="") as f:
        rows = []
        for r in csv.DictReader(f):
            r = {(k or "").strip().lower(): (v.strip() if isinstance(v, str) else "") for k, v in r.items() if k}
            if any(r.values()):
                rows.append(r)
        return rows


def write(name, rows, folder=None):
    cols = COLUMNS[name][:]
    for r in rows:
        for k in r:
            if k and k not in cols:
                cols.append(k)
    p = os.path.join(folder, name + ".csv") if folder else path(name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (r.get(k) or "") for k in cols})


def site():
    p = os.path.join(DATA, "site.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def yes(v):
    return (v or "").strip().lower() in YES


def split(v, sep=";"):
    return [x.strip() for x in (v or "").split(sep) if x.strip()]


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s)[:40] or "place"


def year_of(text):
    """The year in a date written any common way: '17 Sep 1849', 'about 1820', 'bef. 1790', '1849-09-17'."""
    m = re.search(r"(?<!\d)(1[0-9]{3}|20[0-9]{2})(?!\d)", text or "")
    return int(m.group(1)) if m else None


def decimal_year(text):
    """A year with the month as a fraction, so events in one year keep their order (1 Jul 1863 -> 1863.5)."""
    t = (text or "").strip()
    if re.fullmatch(r"\d{4}(\.\d+)?", t):
        return float(t)
    y = year_of(t)
    if y is None:
        return None
    months = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    m = re.search(r"\b(" + "|".join(months) + r")[a-z]*\.?", t.lower())
    mi = months.index(m.group(1)) if m else None
    if mi is None:
        m2 = re.search(r"\b\d{4}-(\d{2})(?:-(\d{2}))?", t)
        mi = int(m2.group(1)) - 1 if m2 else None
    if mi is None:
        return float(y)
    d = re.search(r"\b(\d{1,2})\b(?!\d)", re.sub(r"\b\d{4}\b", "", t))
    day = int(d.group(1)) if d else 15
    return round(y + (mi + (min(day, 28) - 1) / 30) / 12, 3)


def is_approx(text):
    return bool(re.search(r"\b(abt|about|approx|circa|ca\.?|c\.|bef|before|aft|after|by|est|estimated|calc|say|or)\b|\?", (text or "").lower()))


def year_word(text):
    """'about 1820' -> 'c. 1820', 'before 1790' -> 'before 1790', '1849' -> '1849'."""
    y = year_of(text)
    if y is None:
        return None
    t = (text or "").lower()
    if re.search(r"\b(bef|before|by)\b", t): return f"before {y}" if "by" not in t else f"by {y}"
    if re.search(r"\b(aft|after)\b", t): return f"after {y}"
    if is_approx(t): return f"c. {y}"
    return str(y)


def joinf(*parts):
    return ", ".join(p for p in parts if p)


def place_name(s):
    """The display form of a place: drop a trailing 'USA' or 'United States'."""
    s = re.sub(r"\s+", " ", (s or "").strip().strip(","))
    s = re.sub(r",\s*(USA|U\.S\.A\.|US|United States( of America)?)\s*$", "", s, flags=re.I)
    return s.strip()


class Tree:
    """Everything in data/, loaded and cross-linked."""

    def __init__(self, folder=None):
        self.folder = folder
        rd = lambda n: read(n, folder)
        self.site = site() if not folder else (json.load(open(os.path.join(folder, "site.json"), encoding="utf-8")) if os.path.exists(os.path.join(folder, "site.json")) else {})
        self.people = rd("people")
        self.relatives = rd("relatives")
        self.sources = rd("sources")
        self.places = rd("places")
        self.events = rd("events")
        self.military = rd("military")
        self.stories = rd("stories")
        self.news = rd("news")
        self.pictures = rd("pictures")
        self.by = {p["id"]: p for p in self.people if p.get("id")}
        self.root = self.site.get("root") or (self.people[0]["id"] if self.people else "")
        self.place_by = {place_name(r["name"]).lower(): r for r in self.places if r.get("name")}

    # ---- the direct line ----
    def generations(self):
        """id -> generation (0 for the root, 1 for parents ...), following father and mother links."""
        gen, q = {}, [self.root]
        if self.root in self.by:
            gen[self.root] = 0
        for i in q:
            p = self.by.get(i)
            if not p: continue
            for k in ("father", "mother"):
                x = p.get(k)
                if x and x in self.by and x not in gen:
                    gen[x] = gen[i] + 1; q.append(x)
        return gen

    def child_of(self):
        """id -> the person in the tree whose parent they are."""
        out = {}
        for p in self.people:
            for k in ("father", "mother"):
                if p.get(k): out.setdefault(p[k], p["id"])
        return out

    def birth_years(self):
        """Known birth years, and an estimate for the rest from their child or parents (28 years a generation)."""
        by = {i: year_of(p.get("born_date")) for i, p in self.by.items()}
        kids = self.child_of()
        for _ in range(12):
            changed = False
            for i, p in self.by.items():
                if by[i]: continue
                k = kids.get(i)
                if k and by.get(k): by[i] = by[k] - 28; changed = True; continue
                ps = [by.get(p.get(x)) for x in ("father", "mother") if by.get(p.get(x))]
                if ps: by[i] = max(ps) + 28; changed = True; continue
                d = year_of(p.get("died_date"))
                if d: by[i] = d - 60; changed = True
            if not changed: break
        return by

    def is_living(self, p, by=None):
        v = (p.get("living") or "").strip().lower()
        if v in YES: return True
        if v in ("no", "n", "false", "0", "dead", "deceased"): return False
        if p.get("died_date") or p.get("died_place") or p.get("buried"): return False
        y = (by or {}).get(p["id"]) or year_of(p.get("born_date"))
        return y is not None and y > THIS_YEAR - 100

    def status(self, p):
        if p["id"] == self.root: return "high"
        return STATUS.get((p.get("status") or "").strip().lower(), "lead")

    # ---- lines (the colours on the wheel) ----
    def lines(self):
        """Each person's family line. The root and parents are 'core'; each grandparent starts a line named for
        their surname, unless people.csv sets a line or site.json lists the lines."""
        gen, conf = self.generations(), self.site.get("lines") or {}
        out = {i: "core" for i, g in gen.items() if g <= 1}
        r = self.by.get(self.root, {})
        gps = [self.by.get(self.by.get(r.get(a), {}).get(b)) for a in ("father", "mother") for b in ("father", "mother")]
        gps = [g for g in gps if g]
        names = {}
        for g in gps:
            key = (g.get("line") or slug(self.family_name(g)) or g["id"]).lower()
            if key in names.values(): key = key + "2"
            names[g["id"]] = key
            q = [g["id"]]
            for i in q:
                if i in out: continue
                out[i] = names[g["id"]]
                pp = self.by.get(i, {})
                q += [pp[k] for k in ("father", "mother") if pp.get(k) in self.by]
        for p in self.people:   # people.csv may set a line by hand for anyone above the grandparents
            if p.get("line") and gen.get(p["id"], 9) >= 2: out[p["id"]] = p["line"].lower()
        for p in self.people:
            out.setdefault(p["id"], "core")
        # labels and colours
        L = {"core": [f"{first(self.by[self.root])}’s family" if self.root in self.by else "Your family", "#5A4A3C"]}
        order = []
        for g in gps:
            k = names[g["id"]]
            if k not in L:
                L[k] = [self.family_name(g) or g["name"], PALETTE[len(order) % len(PALETTE)]]; order.append(k)
        for k in sorted(set(out.values())):
            if k not in L:
                L[k] = [k.title(), PALETTE[len(order) % len(PALETTE)]]; order.append(k)
        for k, v in conf.items():
            if isinstance(v, list) and len(v) == 2: L[k] = v
        return out, L, order + ["core"]

    def sides(self):
        """Labels for the side switch: 'Hill side' / 'Smith side', from the parents' fathers' surnames."""
        s = dict(self.site.get("sides") or {})
        r = self.by.get(self.root, {})
        dad, mom = self.by.get(r.get("father")), self.by.get(r.get("mother"))
        dn = self.family_name(dad) if dad else ""
        mn = self.family_name(mom) if mom else ""
        if dn and mn and dn != mn:
            s.setdefault("dad", dn + " side"); s.setdefault("mom", mn + " side")
            s.setdefault("dadT", dn); s.setdefault("momT", mn)
        s.setdefault("dad", "Dad’s side"); s.setdefault("mom", "Mom’s side")
        return s

    def family_name(self, p):
        """The surname someone was born with: a woman's from her father, or the middle of 'Mary Webb Ashford'."""
        if (p.get("sex") or "").lower() == "f":
            f = self.by.get(p.get("father"))
            if f: return surname(f["name"])
            return maiden(p["name"])
        return surname(p["name"])

    def place(self, name):
        return self.place_by.get(place_name(name).lower())


def surname(name):
    w = re.sub(r"\b(Jr|Sr|II|III|IV|V)\.?$", "", (name or "").strip()).strip(" ,").split()
    return w[-1] if w else ""


def maiden(name):
    w = (name or "").split()
    return w[-2] if len(w) >= 3 else (w[-1] if w else "")


def first(p):
    return ((p.get("short") or p.get("name") or "").split() or [""])[0]


def short_name(p):
    if p.get("short"): return p["short"]
    w = p["name"].split()
    if len(w) <= 2: return p["name"]
    suf = w[-1] if re.fullmatch(r"(Jr|Sr|II|III|IV)\.?", w[-1]) else ""
    core = w[:-1] if suf else w
    return " ".join([core[0], core[-1]] + ([suf] if suf else []))


def years(p, living):
    if living: return "Living"
    b, d = year_word(p.get("born_date")), year_word(p.get("died_date"))
    if b and d: return f"{b}–{d}"
    if b: return f"b. {b}"
    if d: return f"d. {d}"
    return "Dates unknown"


def paragraphs(text):
    t = (text or "").replace("\r\n", "\n")
    parts = re.split(r"\n\s*\n|\s*\|\|\s*", t)
    return [re.sub(r"\s+", " ", x).strip() for x in parts if x.strip()]


def weak_password(pw):
    """True for a placeholder or an easily guessed password (the publish run warns; SETUP.md has the agent ask)."""
    pw = (pw or "").strip().lower()
    return len(pw) < 8 or bool(re.fullmatch(r"(change-?me|test|pass(word)?|family|secret|admin|hello|welcome|letmein|qwerty|abc|preview|tree|[a-z]+family)\d*!?", pw)) \
        or pw.isdigit()
