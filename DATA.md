# The data files

Everything on the site comes from the files in `data/`. They are plain CSV files (open them in any spreadsheet
program or text editor; save as CSV, UTF-8). The first row is the header; keep the column names exactly as
below. Columns can be in any order, and empty cells are fine. `examples/sample/` has a small finished tree to
copy from.

Any subset of a file's columns is fine, in any order, as long as the header names match. Lists inside one cell are separated by semicolons: `cen1880; will1871`. A story's paragraphs are separated by a
blank line inside the cell, or by ` || ` if your tool can't write line breaks.

---

## data/site.json

```json
{
  "title": "The Smith family",
  "tagline": "{gens} generations, from the {century}s to today.",
  "root": "johnSmith1985",
  "home": "Texas",
  "living": "names",
  "war_cards": true,
  "war_shading": true
}
```

| key | meaning |
|---|---|
| `title` | the site's name, on the login page and at the top |
| `tagline` | the line on the login page; `{gens}` and `{century}` are filled in from the tree |
| `root` | the `id` of the person the tree is about (usually the owner) |
| `home` | the state or country the family ended up in; the Facts tab lists who "came to" it. Left out, it's worked out from the tree |
| `living` | `names` (default): living people show only as names. `full`: show their dates, places and stories too (only for a site shared with close family) |
| `war_cards`, `war_shading` | `false` turns off the full-screen war title cards, or the shaded front lines, on the map |
| `sides` | optional: `{"dad": "Smith side", "mom": "Jones side"}` to name the side switch yourself. Left out, it's the parents' surnames |
| `lines` | optional: colours for family lines, e.g. `{"smith": ["Smith", "#2F4F80"]}`. Left out, each grandparent starts a line in its own colour |
| `storage_key` | optional: a name for the browser's "remember me"; change it only if two sites share a web address |

The password is **not** in this file. It's the `SITE_PASSWORD` secret (README.md, step 3).

## data/people.csv — the root person and their direct ancestors

Only the root and their parents, grandparents and so on go here: the site is a pedigree. Brothers, sisters,
aunts, uncles and cousins go in `relatives.csv`.

| column | meaning | example |
|---|---|---|
| `id` | a short unique name, never changed once set: first name + surname + birth year in camelCase (`jamesAshford1866`; no year known: `jamesAshford`). In a file uploaded to `inbox/` you may leave it blank and put parents' full names in `father`/`mother` instead; ids are made for you | `jamesAshford1866` |
| `name` | full name. Women: given names, maiden surname, then married surname (`Ruth Miller Ashford`). Maiden name unknown: given names and married surname, and say so in `still_to_find` | `Sarah Webb Ashford` |
| `short` | optional shorter name for the tree and map | `Sarah Ashford` |
| `sex` | `m` or `f` | `m` |
| `father`, `mother` | the parent's `id` (or, in an inbox upload, their exact full name as written in their own row); blank if unknown | `johnAshford1838` |
| `status` | how well the link **from this person to their child** is proven: `Confirmed`, `Solid`, `Not yet proven` or `Lead` (AGENTS.md, section 4). The root is always Confirmed | `Solid` |
| `born_date`, `died_date` | as precise as known: `14 Feb 1850`, `Feb 1850`, `1850`, `about 1850`, `before 1790`, `after 1860` | `about 1838` |
| `born_place`, `died_place` | smallest to largest, comma-separated, no "USA" | `Xenia, Greene Co., Ohio` |
| `buried` | cemetery and place | `Woodland Cemetery, Dayton, Ohio` |
| `married` | spouse (the other parent), date, place | `Mary Tate, 3 May 1862, Xenia, Ohio` |
| `living` | `yes` or `no` to override the automatic rule (no death info and born under 100 years ago = living) | |
| `line` | optional family-line key (sets the colour group); normally left blank | |
| `tags` | any of `vet`, `imm`, `faith`, `teach`, with an optional note after a colon | `imm: Bavaria to Indianapolis, 1923; faith: Methodist preacher` |
| `story` | the card's story, in paragraphs (AGENTS.md, section 6), including the `Solid (date): ...` proof paragraph | |
| `still_to_find` | one sentence: the most useful missing record | `His will, which would name his children.` |
| `sources` | keys from `sources.csv`, semicolon-separated | `cen1880A; will1871` |
| `quote`, `quote_by` | optional: a line from a record or letter shown as a pull quote, and who said it | |
| `adopted` | `f`, `m` or `f; m` if the father or mother in the tree adopted this person | |
| `birth_father`, `birth_mother` | optional ids of birth parents, for an adoption | |

## data/sources.csv

| column | meaning |
|---|---|
| `key` | a short unique name used in `people.csv` `sources` (`cen1880A`, `willJohn1871`) |
| `title` | the full citation: what it is, who made it, when and where, and where it was seen |
| `url` | the link to the record or image (not to a search page) |
| `note` | optional, not shown |

## data/places.csv

Filled in mostly by `python3 tools/check.py --fix`.

| column | meaning |
|---|---|
| `name` | the place exactly as written in people.csv and events.csv |
| `lat`, `lon` | decimal degrees (`39.685`, `-83.930`) |
| `precision` | how exactly the tool matched it: `town`, `county`, `state`, `region`, `country` |
| `checked` | `yes` once a person or agent has set or checked the position; the tool then never changes it |
| `note` | optional |

## data/events.csv — stops on the map

| column | meaning | example |
|---|---|---|
| `person` | the person's id | `johnAshford1838` |
| `date` | when: `1863`, `Jul 1863`, `1 Jul 1863` | `9 Aug 1862` |
| `place` | where (same style as born_place) | `Cedar Mountain, Culpeper Co., Virginia` |
| `what` | `born`, `lived`, `married`, `died` or `war` | `war` |
| `approx` | `yes` if the date is a guess | |
| `note` | what happens, to follow their short name, present tense, no full stop | `is wounded at Cedar Mountain` |

Births and deaths come from people.csv automatically; add rows for everything else (each census that puts them
somewhere new, a marriage, a move, each war stop).

## data/military.csv — the Military tab

| column | meaning | example |
|---|---|---|
| `person` | id | `johnAshford1838` |
| `war` | key from `site/wars.json`: `kpw`, `kgw`, `fiw`, `rev`, `w1812`, `txrev`, `mex`, `cw`, `spam`, `ww1`, `ww2`, `korea`, `cold`, `vietnam`, `gulf` | `cw` |
| `list` | `served` (default), `possible` (not yet tied to him) or `draft` (registered, didn't serve) | |
| `role` | rank and branch | `Private` |
| `unit` | company, regiment, ship, division | `Company C, 7th Ohio Infantry` |
| `side` | for the Civil War and the Revolution: `Union`, `Confederate`, `Patriot`, `Loyalist` | `Union` |
| `text` | two or three sentences on his service | |
| `proof` | `record`, `family` (family history) or `reported` (not yet checked) | `record` |

## data/stories.csv — standout stories (Facts tab and slideshow)

`person, date, title, text`. `date` is when it was added (`2026-12-15`); `text` up to about 80 words.

## data/news.csv — "What's new" on the Facts tab

`date, person, title, text`. `date` is `2026-12-15`; `person` is optional (tapping the item opens their card).

## data/pictures.csv and data/pictures/

| column | meaning |
|---|---|
| `file` | the image's file name in `data/pictures/` (jpg, png or webp) |
| `person` | whose card it goes on |
| `type` | `record`, `portrait`, `photo`, `period` or `war` (AGENTS.md, section 7) |
| `title` | short title: `The 1880 census at Xenia` |
| `where` | place and year: `Xenia, Greene Co., Ohio, 1880` (the year sets its place in the slideshow) |
| `text` | one or two sentences on what it shows, under 320 characters |
| `caption` | credit and license: `FamilySearch image of the original`; for period pictures, the artist and `Public domain` |
| `also` | other ids whose cards should show it too |
| `war` | for `type` = `war`, the war key |
| `keep` | `yes` to always show it first on the card |

## data/relatives.csv — kin off the direct line

Brothers, sisters, uncles and cousins with a story worth telling get a card, opened from their parents' cards.

`id, name, sex, parents, half, born, died, buried, married, tags, story, sources` — `parents` is the ids of
their parents in people.csv (semicolon-separated); `half` is `yes` for a half-sibling.

## research/tasks.csv and research/findings.csv

`tasks.csv` is made by `python3 tools/tasks.py`; don't edit it except the `status` and `claimed_by` columns.

`findings.csv` is the research log, one row per task worked:
`date, task, person, agent, result, summary, sources, files, applied` (AGENTS.md, section 3).
