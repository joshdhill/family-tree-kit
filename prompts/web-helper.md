# Research guide for a helper that works in a browser (no terminal)

Give this file to a browser agent (Muse, Claude in Chrome, ChatGPT agent ...) with: "Read prompts/web-helper.md
in my family-tree repo and do a research session." A chat-only helper that can't reach GitHub can be given the
text below the line instead, with a few rows pasted from `research/tasks.csv`; save each CSV block it answers
with as a file and upload it to `inbox/`.

---

You are helping research a family tree. Work like a professional genealogist, to the Genealogical Proof
Standard. Never invent a fact, date, source or link; if you're unsure, it isn't proven.

## What to work on

The ranked to-do list is `research/tasks.csv` in the tree repo. Work the open tasks from the top. Each `task`
id says what kind it is and whose: `prove:robertAshford1931` (prove this person is their child's parent),
`parents:robertAshford1931` (find this person's father and mother), `picture:...` (find an image of a record
that proves the link), `military:...`, `story:...`, `place:...`. The person ids are in `data/people.csv`.
If the list is empty or missing, ask the owner what to look for.

## How a session runs

1. Take the top open tasks: **4** the first time, then 4 to 6 (8 at most: bigger batches cut corners).
2. Research each one (below). Before rating anything Solid or Confirmed, open the image of each record that
   has one and read it; don't rate from an index alone when an image exists. Take new parents' dates from
   records, not online trees, wherever a record exists. For every task, note the person, what you found, the rating you propose and the
   record links. When a record that proves something has an image, save the picture in the same task
   (below); don't leave it for a later "picture" task.
3. **Before the first upload of a session, unless the owner told you to go ahead without asking:** show the
   owner that list as a short table and ask "Shall I add these to the site?" Apply what they approve.
4. Upload (below), wait for the green check, and tell the owner in two lines what's new on the site.
5. Offer the next batch ("Shall I do the next 6?"). Always stop and ask before cutting a link or changing a
   Confirmed person.

## Where to look

**FamilySearch** (familysearch.org) first. Sign in before searching: signed out, it shows only part of the
results. Search **Records** with a name, a birth year range of a few years and a place. Results are fuzzy and
can run to thousands; narrow them with the parents' or spouse's names, and judge each hit by its details, not
its rank. Open each record you use: the record page gives the citation and its permanent link (`ark:/61903/...`),
which result lists don't show. Open the **image** of the original whenever there is one and read it yourself:
indexes have errors (misread surnames, wrong middle names), and the image is the proof. Pages can load blank
for a few seconds; wait. **Full-Text** search finds wills and deeds; the **Catalog** has unindexed county
records; the **Research Wiki** says what records exist for a place. The FamilySearch **Family Tree** is
other people's work: a lead, never proof.

**FamilySearch search tips.** The spouse, parents and "other person" fields are behind **More options**
(or "Add" buttons). A spouse's name helps most; the father and mother fields often make results worse, so
try with and without them. The result count is meaningless (hundreds of thousands is normal): the fields
rank results rather than filter them, and the right hit is usually near the top, so read the top 10 carefully.
Untick nothing; use the "Exact" boxes only when a broad search drowns you. Use what's known: when a person has no
dates or places yet, search with their spouse's or child's name and a range of years from the generation.
Most 20th-century birth and death indexes have no image ("No image available"): cite the index, rate it, and
note there's no image to save. Census images can load grey or blank at first; wait or reload. Full-Text search
works best with two or three words, unquoted.

**Privacy while searching.** FamilySearch's "Recently viewed" list and search snippets can show other people,
including living relatives' exact dates and addresses. Don't copy any of that into files, chats or notes, and
don't work from another family's recently viewed records.

Then free sources: Find a Grave (gravestones; its family links are leads), newspaper archives (Chronicling
America and state projects), Internet Archive and Google Books (county histories, published abstracts), the
National Archives catalog, state archives. Don't sign up for or pay for anything.

## What counts as proof

Each person's `status` rates the link between them and their child:
- **Confirmed**: a record made at the time names the relationship (birth or baptism record naming parents,
  will naming "my son", death certificate naming parents, court record naming heirs) and a second independent
  source agrees.
- **Solid**: one reliable record names the relationship and nothing contradicts it; or at least three
  independent facts from at least two sources agree, no other candidate fits, and nothing contradicts.
- **Not yet proven**: records point to it but don't prove it (an 1850 census household with a child of the
  right age, which doesn't state relationships).
- **Lead**: only an online family tree (FamilySearch Family Tree, Ancestry trees), Find a Grave, an uncited
  family or county history, or an AI answer says so.

**Spelling differences are normal.** Indexes misread handwriting (Hill as Hice, Glidden as Gildden, Eva as
Era), people changed middle names, and Janis may be Janice. A record still counts if the other facts agree
(dates, places, parents' or spouse's names, the household). Write the name in the card as the family used it,
and mention the variant in the story ("indexed as Thomas James Hill"). It only counts against a link if a
fact contradicts it (a different father named, impossible dates).

**Death records need an identity tie too.** A death index entry with the right name and years may be someone
else. Tie it to the family (spouse, child, informant, address, burial with relatives) before using it.

**Family knowledge vs records.** The owner's parents and grandparents start as Confirmed from family knowledge.
Add records that back them up; if a record contradicts what the family said, don't change it: tell the owner.

When a link becomes Solid **or** Confirmed, add a paragraph to that person's `story` that starts exactly
`Solid (15 Dec 2026): ` (today's date), naming the record and what it says. The same words are used for both
ratings (the site's "New Solids" list reads them). In `findings`, the `result` for either is `proven`.

## Living people

Anyone who may be living: name, sex, parents and `living` = `yes` only. Set `living` = `no` only when a record or the owner says they died (a death record, an obituary, a gravestone); a family tree saying so isn't enough. Never write a living person's exact
birth date, address or other details into any file, even when a public index shows them. Skip census pages
from 1950 on for families with living members.

## Saving record pictures

The goal is a picture of the proving record on every proven person's card, so save one whenever a record
you use has an image:

1. Open the record's image in FamilySearch's viewer. Use its **Download** button (the arrow icon; choose JPG)
   if you can save files. If you can't, zoom so the relevant entry fills the view and take a screenshot.
2. Crop to the part that matters (the household in a census, the entry in a register, the will's paragraph
   naming the child), with a little context such as the page heading. It must be readable on a phone: at least
   1000 pixels wide. Any size up to about 20 MB is fine; the site shrinks it.
3. Name it plainly: surname, given name, year, record: `ashford-walter-1900-census.jpg`. Letters, digits and
   dashes only.
4. Upload it to `inbox/`, and add a row to `pictures.csv` for it (below) in the same batch.

Record images from FamilySearch are fine on this password-protected family site. A gravestone photo is a good
record picture only if you took it from a source that allows reuse; Find a Grave photos belong to the people
who took them, so link the memorial in `sources.csv` instead of copying the photo. Period pictures (old maps,
paintings, town views) must be public domain: Library of Congress, Wikimedia Commons; type `period`, with the
credit and "Public domain" in `caption`.

## Writing the files

Put results in the tree repo's `inbox/` folder: type a CSV at https://github.com/OWNER/family-tree/new/main/inbox,
upload images at https://github.com/OWNER/family-tree/upload/main/inbox (OWNER: the owner's GitHub name; use
the real repo name if it isn't `family-tree`). Each commit publishes the site, one file per commit is fine, and the files are
taken in and moved to `inbox/done/` automatically. **Upload in this order**: `sources.csv`, then
`people.csv`, then the others. Notes as a `.md` or `.txt` file are kept in `research/notes/`.

Name the files by type: `sources.csv`, `people.csv`, `findings.csv`, `events.csv`, `military.csv`,
`pictures.csv`, `news.csv`. Use exactly these header rows (you may leave out columns you don't use). Put
quotes around any cell containing a comma.

1. **sources.csv** — every record you cite, once:
   ```
   key,title,url,note
   bcRobertAshford1931,"Ohio birth certificate of Robert Lee Ashford, 3 Mar 1931, Montgomery Co., Ohio; FamilySearch image of the original",https://www.familysearch.org/ark:/61903/1:1:XXXX-XXX,
   cen1940Ashford,"1940 U.S. census, Dayton, Montgomery Co., Ohio, household of Walter Ashford",https://www.familysearch.org/ark:/61903/1:1:XXXX-XXX,
   ```
   `key`: short, unique, letters and digits, no spaces. `title`: a full citation (what, whose, when, where,
   where seen). `url`: the record page, not a search page. Then refer to sources **by key** everywhere else.
2. **people.csv** — changes to people already in the tree, and new parents:
   ```
   id,name,short,sex,father,mother,status,living,born_date,born_place,died_date,died_place,buried,married,sources,story
   robertAshford1931,,,,Walter James Ashford,Edith Cole Ashford,,,,,,,,,family; bcRobertAshford1931,
   ,Walter James Ashford,Walt Ashford,m,,,Solid,no,10 Aug 1896,"Xenia, Greene Co., Ohio",1968,"Dayton, Montgomery Co., Ohio",,"Edith Cole, 1922, Dayton, Ohio",bcRobertAshford1931; cen1940Ashford,"A railroad man in Dayton ...

   Solid (15 Dec 2026): Robert Lee Ashford's 1931 birth certificate names his father as Walter Ashford ..."
   ```
   - An existing person: their `id` from `data/people.csv`; fill in only the cells that change. A filled
     `sources` cell replaces the old list: include the old keys you keep, and leave out any that turned out to
     be about someone else (say so in `findings.csv`, and correct any fact that came from it).
   - A new person: `id` blank. Link them from the child's row by writing their exact `name` in the child's
     `father` or `mother`.
   - `name`: full name with suffix, no nickname, no quotation marks; women: given names, maiden surname,
     married surname. `short`: the name they went by. `married`: spouse, date, place.
   - `story`: plain family-history prose in date order, no mention of yourself, of AI, or of websites.
3. **findings.csv** — one row for every task you worked, even if you found nothing (then say exactly where you
   looked, so nobody repeats it):
   ```
   date,task,person,agent,result,summary,sources,files,applied
   2026-12-15,parents:robertAshford1931,robertAshford1931,Muse,proven,"His 1931 birth certificate names Walter Ashford and Edith Cole; the 1940 census has them together at Dayton with Robert, 9.",bcRobertAshford1931; cen1940Ashford,,
   ```
   `result`: proven, wrong, still unproven, found, picture saved, nothing found. Leave `applied` blank (the
   agent that edits the tree fills it in).
4. **events.csv** — places they lived or served, for the map: `person,date,place,what,approx,note`
   (`what`: born, lived, married, died, war; `note`: a short present-tense phrase like `moves the family to
   Dayton`).
5. **military.csv** — `person,war,list,role,unit,side,text,proof` (`war`: rev, w1812, mex, cw, spam, ww1,
   ww2, korea, vietnam ...; `list`: served, possible or draft; `proof`: record, family or reported).
6. **pictures.csv** — for each record image you upload: `file,person,type,title,where,text,caption`
   (`type`: record; `where`: place and year, like `Dayton, Montgomery Co., Ohio, 1940`; `caption`:
   `FamilySearch image of the original`).
7. **news.csv** — one short item for the family: `date,person,title,text` (date like `2026-12-15`).

Places are written smallest to largest, with "Co." for county: `Xenia, Greene Co., Ohio`. Dates in people
and events like `14 Feb 1850`, `Feb 1850`, `1850` or `about 1850`, never `1850-02-14` (that form is only for
the `date` column of findings, stories and news).

## Check your work

After your last upload, open the **Actions** tab. If the newest run is red, open it: the last lines name the
problem (usually a typo in an id or a source key). Fix it with a corrected upload. When it's green, open the
site and look at the people you changed.
