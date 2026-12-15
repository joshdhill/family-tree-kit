"""Find map coordinates for a place name, with no internet needed.

    python3 tools/places.py "Goodrich, Polk Co., Texas"      # look one up
    python3 tools/places.py --fill                           # fill every blank row of data/places.csv

Place names are written smallest to largest, separated by commas: "town, county, state, country".
The lookup tries the town, then the county, then the state or country. The answer is only as precise as the
level it matched ("town", "county", "state", "country"), and data/places.csv records that level so a person
or an agent can see which places are rough and fix them by hand (set checked to "yes" when you do, and the
tool will never touch that row again).

Built-in data: GeoNames (CC BY 4.0, geonames.org) for towns, and US ZIP code centroids for counties and states.
"""
import csv, gzip, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAZ = os.path.join(ROOT, "tools", "gazetteer.json.gz")

# historic and sub-national regions the gazetteer does not have as rows (rough centres)
REGIONS = {
    "england": (52.6, -1.5), "scotland": (56.8, -4.2), "wales": (52.3, -3.7), "ireland": (53.2, -7.9),
    "northern ireland": (54.6, -6.7), "ulster": (54.6, -6.9), "great britain": (53.5, -2.0), "britain": (53.5, -2.0),
    "united kingdom": (53.5, -2.0), "uk": (53.5, -2.0), "isle of man": (54.23, -4.53),
    "devon": (50.7, -3.8), "cornwall": (50.4, -4.9), "somerset": (51.1, -3.0), "dorset": (50.8, -2.3),
    "wiltshire": (51.3, -1.9), "hampshire": (51.06, -1.3), "sussex": (50.93, -0.3), "kent": (51.2, 0.7),
    "essex": (51.8, 0.6), "suffolk": (52.2, 1.0), "norfolk": (52.65, 1.0), "lincolnshire": (53.1, -0.3),
    "yorkshire": (53.9, -1.4), "lancashire": (53.8, -2.6), "cheshire": (53.2, -2.6), "derbyshire": (53.1, -1.6),
    "nottinghamshire": (53.1, -1.0), "gloucestershire": (51.8, -2.2), "oxfordshire": (51.8, -1.3),
    "buckinghamshire": (51.8, -0.8), "hertfordshire": (51.8, -0.2), "middlesex": (51.55, -0.35),
    "surrey": (51.25, -0.4), "berkshire": (51.45, -1.15), "northamptonshire": (52.3, -0.9),
    "warwickshire": (52.3, -1.6), "worcestershire": (52.2, -2.2), "shropshire": (52.6, -2.75),
    "staffordshire": (52.8, -2.0), "cambridgeshire": (52.3, 0.05), "northumberland": (55.2, -2.0),
    "cumberland": (54.6, -3.1), "durham": (54.7, -1.7), "london": (51.507, -0.128),
    "ayrshire": (55.45, -4.6), "lanarkshire": (55.6, -3.8), "fife": (56.2, -3.1), "perthshire": (56.5, -3.8),
    "antrim": (54.85, -6.25), "county antrim": (54.85, -6.25), "down": (54.35, -5.9), "tyrone": (54.6, -7.3),
    "cork": (51.9, -8.47), "county cork": (51.95, -8.8), "dublin": (53.35, -6.26), "galway": (53.27, -9.05),
    "germany": (51.0, 10.4), "prussia": (52.5, 13.4), "east prussia": (54.7, 20.5), "bavaria": (48.9, 11.4),
    "bayern": (48.9, 11.4), "wurttemberg": (48.65, 9.15), "baden": (48.5, 8.2), "baden-wurttemberg": (48.6, 9.0),
    "palatinate": (49.35, 7.9), "pfalz": (49.35, 7.9), "rhineland": (50.3, 7.3), "hesse": (50.6, 9.0),
    "hessen": (50.6, 9.0), "saxony": (51.0, 13.3), "sachsen": (51.0, 13.3), "hanover": (52.4, 9.7),
    "hannover": (52.4, 9.7), "westphalia": (51.9, 8.0), "brunswick": (52.27, 10.52), "mecklenburg": (53.6, 12.4),
    "pomerania": (53.9, 15.0), "silesia": (51.0, 17.0), "bohemia": (49.8, 14.5), "moravia": (49.4, 17.0),
    "alsace": (48.3, 7.5), "lorraine": (48.9, 6.2), "holland": (52.3, 4.8), "netherlands": (52.2, 5.3),
    "the netherlands": (52.2, 5.3), "flanders": (51.0, 3.7), "switzerland": (46.8, 8.2), "galicia": (49.8, 22.0),
    "upper canada": (44.0, -79.0), "lower canada": (46.5, -72.0), "new france": (46.8, -71.2),
    "ontario": (44.5, -79.5), "quebec": (46.8, -71.2), "nova scotia": (45.0, -63.0), "new brunswick": (46.5, -66.2),
    "acadia": (45.5, -64.5), "cape breton island": (46.1, -60.7), "prince edward island": (46.3, -63.2),
    "manitoba": (49.9, -97.1), "russia": (55.75, 37.6), "poland": (52.1, 19.4), "ukraine": (49.0, 31.0),
    "norway": (60.5, 8.5), "sweden": (60.1, 15.0), "denmark": (56.0, 10.0), "france": (46.6, 2.4),
    "italy": (42.8, 12.6), "spain": (40.2, -3.6), "mexico": (23.6, -102.5), "canada": (50.0, -96.0),
    "united states": (39.8, -98.6), "usa": (39.8, -98.6), "america": (39.8, -98.6),
    "republic of texas": (31.0, -97.5), "indian territory": (35.5, -96.5), "dakota territory": (45.5, -100.0),
    "mexican texas": (31.0, -97.5), "colonial virginia": (37.5, -78.0), "atlantic ocean": (40.0, -40.0),
    "at sea": (40.0, -40.0),
}
COUNTRY_WORDS = {"usa", "us", "u.s.", "u.s.a.", "united states", "united states of america", "america", "united states of america usa"}
STATE_ABBR_EXTRA = {"tenn": "TN", "miss": "MS", "ala": "AL", "ark": "AR", "ky": "KY", "va": "VA", "nc": "NC",
                    "sc": "SC", "ga": "GA", "tex": "TX", "penn": "PA", "penna": "PA", "mass": "MA", "conn": "CT",
                    "ind": "IN", "ill": "IL", "mich": "MI", "wis": "WI", "minn": "MN", "mo": "MO", "kan": "KS",
                    "kans": "KS", "neb": "NE", "okla": "OK", "colo": "CO", "cal": "CA", "calif": "CA", "fla": "FL",
                    "la": "LA", "md": "MD", "del": "DE", "nj": "NJ", "ny": "NY", "vt": "VT", "nh": "NH", "me": "ME",
                    "ri": "RI", "wva": "WV", "w va": "WV", "west va": "WV", "oh": "OH", "ia": "IA", "d.c.": "DC",
                    "dc": "DC", "washington dc": "DC", "washington d.c.": "DC"}

_G = None


def plain(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 .'-]", " ", s.lower())).strip()


def load():
    global _G
    if _G: return _G
    g = json.load(gzip.open(GAZ, "rt", encoding="utf-8"))
    st = {plain(v): k for k, v in g["states"].items()}
    st.update({k.lower(): k for k in g["states"]}); st.update(STATE_ABBR_EXTRA)
    cn = {plain(v): k for k, v in g["countries"].items()}
    town, county, state, country = {}, {}, {}, {}
    for kind, name, cc, adm, la, lo in g["rows"]:
        n = plain(name)
        if kind == "t":
            town.setdefault((n, cc, adm), (la, lo)); town.setdefault((n, cc, ""), (la, lo))
        elif kind == "c":
            county[(re.sub(r" (county|parish|borough|census area|city and borough|municipality)$", "", n), adm)] = (la, lo)
        elif kind == "s": state[adm] = (la, lo)
        elif kind == "n": country[cc] = (la, lo)
    _G = dict(st=st, cn=cn, town=town, county=county, state=state, country=country)
    return _G


def geocode(name):
    """(lat, lon, precision) for a place name, or None."""
    G = load()
    parts = [plain(p) for p in str(name).split(",") if plain(p)]
    parts = [re.sub(r"^(near|probably|possibly|prob\.?|poss\.?|of|in) ", "", p) for p in parts]
    parts = [re.sub(r"^(province|colony|state|commonwealth) of ", "", re.sub(r" (colony|province|territory)$", "", p)) for p in parts]
    while parts and re.fullmatch(r"(british |english )?(colonial america|american colonies|u\.?s\.? colonies|british america|colonies|thirteen colonies|north america|new spain)", parts[-1]):
        parts.pop()
    while parts and parts[-1] in COUNTRY_WORDS: parts.pop()
    if not parts: return None
    G0 = G["st"]
    if parts[-1].rstrip(".") not in G0 and parts[-1].rstrip(".") not in G["cn"] and parts[-1] not in REGIONS:
        w = parts[-1].split()   # "Coleman Co TX" or "Keechy Leon Co TX": the state was written without a comma
        for n in (2, 1):
            if len(w) > n and " ".join(w[-n:]).rstrip(".") in G0:
                parts = parts[:-1] + ([" ".join(w[:-n])] if w[:-n] else []) + [" ".join(w[-n:])]; break
    last = parts[-1].rstrip(".")
    sc = G["st"].get(last) or G["st"].get(last.replace(".", ""))
    if sc:
        rest = parts[:-1]
        cnty = [re.sub(r"\s+(co\.?|county|cnty|parish|par\.?)$", "", p).strip(" .") for p in rest]
        for i, p in enumerate(rest):
            is_cty = bool(re.search(r"\b(co\.?|county|cnty|parish)$", p))
            if not is_cty and (p, "US", sc) in G["town"] and not (i == len(rest) - 1 and len(rest) > 1 and (cnty[i], sc) in G["county"]):
                la, lo = G["town"][(p, "US", sc)]; return la, lo, "town"
        for p in cnty:
            if (p, sc) in G["county"]:
                la, lo = G["county"][(p, sc)]; return la, lo, "county"
        for p in rest:   # a town written without its county, matched after the county check
            if (p, "US", sc) in G["town"]:
                la, lo = G["town"][(p, "US", sc)]; return la, lo, "town"
        if sc in G["state"]:
            la, lo = G["state"][sc]; return la, lo, "state"
    cc = G["cn"].get(last)
    if cc:
        for p in parts[:-1]:
            if (p, cc, "") in G["town"]:
                la, lo = G["town"][(p, cc, "")]; return la, lo, "town"
        for p in parts[:-1]:
            if p in REGIONS: return REGIONS[p] + ("region",)
        if last in REGIONS: return REGIONS[last] + ("country",)
        if cc in G["country"]:
            la, lo = G["country"][cc]; return la, lo, "country"
    if last in REGIONS:
        # a town in a historic region ("Heilbronn, Wurttemberg"): try it anywhere in Europe's big list
        for p in parts[:-1]:
            hit = next(((la, lo) for (n, c, a), (la, lo) in G["town"].items() if n == p and a == "" and c != "US"), None)
            if hit: return hit + ("town",)
        return REGIONS[last] + ("region",)
    return None


def fill(path=None, quiet=False):
    """Fill blank lat/lon in data/places.csv. Rows marked checked=yes are never changed."""
    path = path or os.path.join(ROOT, "data", "places.csv")
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    changed, missing = 0, []
    for r in rows:
        if (r.get("checked") or "").strip().lower() in ("yes", "y", "true"): continue
        if (r.get("lat") or "").strip() and (r.get("lon") or "").strip(): continue
        g = geocode(r["name"])
        if g:
            r["lat"], r["lon"], r["precision"] = f"{g[0]:.3f}", f"{g[1]:.3f}", g[2]; changed += 1
        else:
            missing.append(r["name"])
    if changed:
        write_rows(path, rows, ["name", "lat", "lon", "precision", "checked", "note"])
    if not quiet:
        print(f"filled {changed} places" + (f"; no match for {len(missing)}: " + "; ".join(missing[:20]) if missing else ""))
    return changed, missing


def write_rows(path, rows, cols):
    extra = [k for r in rows for k in r if k not in cols and k]
    cols = cols + [k for k in dict.fromkeys(extra)]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for r in rows: w.writerow({k: (r.get(k) or "") for k in cols})


if __name__ == "__main__":
    if "--fill" in sys.argv: fill()
    else:
        for a in sys.argv[1:]: print(a, "->", geocode(a))
