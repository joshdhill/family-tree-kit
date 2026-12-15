#!/usr/bin/env python3
"""Take in whatever was dropped into inbox/: CSV rows, GEDCOM files and pictures. The GitHub Action runs this on
every push, so a helper that can only upload files (through github.com, "Add file", "Upload files") can still
add to the tree. Agents with the repo checked out can run it too:

    python3 tools/inbox.py

What it does with each file in inbox/:
  *.csv   Works out which data file it belongs to from its header row (see DATA.md) and merges the rows in:
          people.csv rows with an id that already exists UPDATE that person (only the cells that are filled in);
          rows with a new or blank id are ADDED. sources (by key) and places (by name) work the same way.
          Rows for events, military, stories, news, pictures, relatives and research/findings are added.
          In a people row, father and mother may be an id OR the exact name of someone already in the tree
          or in the same file.
  *.ged   Imported with tools/import_gedcom.py (added to the tree if it already has people).
  images  Moved to data/pictures/ (list them in a pictures CSV in the same upload so they show on a card).
  other   Left where they are for an agent to read (a PDF, a transcription, notes).

Each file it took in is moved to inbox/done/ with today's date in front of its name.
"""
import csv, datetime, os, re, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402

INBOX = os.path.join(D.ROOT, "inbox")
DONE = os.path.join(INBOX, "done")
IMG = re.compile(r"\.(jpe?g|png|webp|gif|tiff?|bmp)$", re.I)
KEYS = {"people": "id", "sources": "key", "places": "name"}
FINDINGS = os.path.join(D.ROOT, "research", "findings.csv")
FCOLS = ["date", "task", "person", "agent", "result", "summary", "sources", "files", "applied"]


def kind_of(header, fname=""):
    h, fname = set(header), fname.lower()
    if {"result", "summary"} <= h: return "findings"
    if "parents" in h and "name" in h: return "relatives"
    if {"id", "name"} <= h and ({"father", "mother", "status", "born_date"} & h): return "people"
    if {"key", "title"} <= h: return "sources"
    if {"name", "lat", "lon"} <= h: return "places"
    if {"file", "person"} <= h: return "pictures"
    if {"person", "war"} <= h: return "military"
    if {"person", "place"} <= h and ({"date", "what"} & h): return "events"
    if {"date", "title", "text"} <= h and "file" not in h:   # stories and news share columns: the file name decides
        return "stories" if "stor" in fname else "news"
    return None


def merge(kind, rows, log):
    if kind == "findings":
        old = list(csv.DictReader(open(FINDINGS, encoding="utf-8-sig"))) if os.path.exists(FINDINGS) else []
        with open(FINDINGS, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FCOLS, extrasaction="ignore"); w.writeheader()
            for r in old + rows: w.writerow({k: r.get(k, "") for k in FCOLS})
        log.append(f"{len(rows)} findings"); return
    have = D.read(kind)
    key = KEYS.get(kind)
    if kind == "people":
        rows = resolve_people(have, rows, log)
    if kind in ("people", "relatives"):
        rows = source_keys(rows, log)
    if not key:
        seen = {tuple(sorted(r.items())) for r in have}
        new = [r for r in rows if tuple(sorted(r.items())) not in seen]
        D.write(kind, have + new); log.append(f"{len(new)} {kind} rows added"); return
    idx = {norm(kind, r.get(key, "")): r for r in have}
    add = upd = 0
    for r in rows:
        k = norm(kind, r.get(key, ""))
        if k and k in idx:
            for c, v in r.items():
                if v and c != key: idx[k][c] = v
            upd += 1
        elif r.get(key):
            have.append(r); idx[k] = r; add += 1
    D.write(kind, have); log.append(f"{kind}: {add} added, {upd} updated")


def norm(kind, v):
    return D.place_name(v).lower() if kind == "places" else v.strip()


def source_keys(rows, log):
    """A helper may write a full citation in `sources` instead of a key from sources.csv. Turn each one into a
    sources.csv row with a key, so the upload works either way."""
    src = D.read("sources")
    keys = {r["key"] for r in src if r.get("key")}
    by_title = {r.get("title", "").strip().lower(): r["key"] for r in src if r.get("key")}
    made = 0
    for r in rows:
        if not r.get("sources"): continue
        out = []
        # citations may themselves contain semicolons; a part is a key only if it already exists or looks like one
        for part in D.split(r["sources"]):
            if part in keys or re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,40}", part) and part not in by_title:
                out.append(part); continue
            k = by_title.get(part.lower())
            if not k:
                url = (re.search(r"https?://\S+", part) or [None])[0] or ""
                base = "src" + re.sub(r"[^A-Za-z0-9]", "", D.unicodedata.normalize("NFKD", part).encode("ascii", "ignore").decode().title())[:18]
                k, n = base, 2
                while k in keys: k = f"{base}{n}"; n += 1
                src.append({"key": k, "title": re.sub(r"\s*https?://\S+", "", part).strip(" ,;") or part, "url": url.rstrip(".,;)")})
                keys.add(k); by_title[part.lower()] = k; made += 1
            out.append(k)
        r["sources"] = "; ".join(dict.fromkeys(out))
    if made:
        D.write("sources", src); log.append(f"{made} citations turned into sources.csv rows")
    return rows


def resolve_people(have, rows, log):
    """Give new people ids, and turn parent names into ids."""
    used = {p["id"] for p in have}
    byname = {}
    for p in have: byname.setdefault(p["name"].strip().lower(), []).append(p["id"])
    for r in rows:
        if not r.get("id"):
            w = re.sub(r"[^A-Za-z ]", "", D.unicodedata.normalize("NFKD", r.get("name", "")).encode("ascii", "ignore").decode()).split()
            w = [x for x in w if x.lower() not in ("jr", "sr", "ii", "iii", "iv", "dr", "rev", "mr", "mrs")]   # suffixes and titles are not surnames
            base = (w[0].lower() + "".join(x.title() for x in w[1:][-1:]) if w else "person") + str(D.year_of(r.get("born_date")) or "")
            i, n = base, 2
            while i in used: i = f"{base}_{n}"; n += 1
            r["id"] = i
        used.add(r["id"])
        byname.setdefault(r.get("name", "").strip().lower(), []).append(r["id"])
    ids = used
    for r in rows:
        for k in ("father", "mother"):
            v = (r.get(k) or "").strip()
            if v and v not in ids:
                hit = byname.get(v.lower(), [])
                if len(set(hit)) == 1: r[k] = hit[0]
                else: log.append(f"WARNING: {r['id']}: {k} '{v}' {'matches several people' if hit else 'is not in the tree'}; left as written")
    return rows


def main():
    if not os.path.isdir(INBOX): return
    files = sorted(f for f in os.listdir(INBOX) if os.path.isfile(os.path.join(INBOX, f)) and not f.startswith(".") and f.lower() != "readme.md")
    if not files:
        print("inbox: nothing new"); return
    os.makedirs(DONE, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    took, left = [], []
    # GEDCOM first (it may create the people the CSVs refer to), then CSV, then pictures
    order = sorted(files, key=lambda f: (0 if f.lower().endswith(".ged") else 1 if f.lower().endswith(".csv") else 2, f))
    for f in order:
        p, log = os.path.join(INBOX, f), []
        if f.lower().endswith(".ged"):
            args = [sys.executable, os.path.join(D.ROOT, "tools", "import_gedcom.py"), p]
            if D.read("people"): args += ["--merge", "--root", D.site().get("root_name") or "auto"]
            else: args += ["--root", D.site().get("root_name") or "auto"]   # auto: the person with the most ancestors
            r = subprocess.run(args, capture_output=True, text=True); log.append("imported")
            print(r.stdout.strip(), r.stderr.strip())
            if r.returncode: left.append(f); continue
        elif f.lower().endswith(".csv"):
            rows = D.read(os.path.splitext(f)[0], INBOX)
            if not rows: log.append("empty")
            else:
                kind = kind_of(set(rows[0].keys()), f)
                if not kind:
                    print(f"inbox: {f}: can't tell which data file its columns belong to (see DATA.md); left in inbox"); left.append(f); continue
                merge(kind, rows, log)
        elif IMG.search(f):
            dst = os.path.join(D.DATA, "pictures", f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.exists(dst) and open(dst, "rb").read() != open(p, "rb").read():
                print(f"inbox: data/pictures/{f} already exists with different content; rename the new one"); left.append(f); continue
            shutil.copy2(p, dst); log.append("moved to data/pictures/")
        elif re.search(r"\.(md|txt)$", f, re.I):   # research notes: kept with the research log
            nd = os.path.join(D.ROOT, "research", "notes"); os.makedirs(nd, exist_ok=True)
            shutil.copy2(p, os.path.join(nd, f"{stamp} {f}")); log.append("moved to research/notes/")
        else:
            left.append(f); continue
        dst, n = os.path.join(DONE, f"{stamp} {f}"), 2
        while os.path.exists(dst): dst = os.path.join(DONE, f"{stamp} {n} {f}"); n += 1   # keep every upload
        shutil.move(p, dst)
        took.append(f); print(f"inbox: {f}: " + "; ".join(log))
    if left: print("inbox: left for an agent to read: " + ", ".join(left))
    st = D.site()
    if took and not st.get("root") and D.read("people"):   # the first person uploaded is the center of the tree
        import json
        st["root"] = D.read("people")[0]["id"]
        json.dump(st, open(os.path.join(D.DATA, "site.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if took:   # new places get map positions straight away
        subprocess.run([sys.executable, os.path.join(D.ROOT, "tools", "check.py"), "--fix"], capture_output=True)


if __name__ == "__main__":
    main()
