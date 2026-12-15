# Family tree kit

A private, password-protected family-tree website that an AI agent researches and keeps up to date for you:

- **Tree**: a wheel of your ancestors. Tap anyone to read their story and see their records.
- **Map**: press play to watch the family's lives and moves through the years, with wars marked in red.
- **Facts**: how many ancestors are proven, the newest finds, standout stories.
- **Military**: everyone who served, war by war.
- **Slideshow**: a full-screen show of their stories and pictures, for the TV.

## Getting started

You need a free GitHub account (github.com) and an AI agent: one that works in a terminal (Claude Code,
Codex, Gemini CLI, Cursor) or one that works in a web browser (Muse, Claude in Chrome, ChatGPT agent). Tell it:

> Set up my family tree site using github.com/joshdhill/family-tree-kit. Follow its SETUP.md.

It will ask you for a password for the site and about your family, ask you to sign it in to GitHub, and do
the rest. A few minutes later you get the site's address. Share it and the password with your family.

After that, whenever you want more research done:

> Run a research session on my family tree. (Agents read AGENTS.md in your `family-tree` repo; browser
> agents read `prompts/web-helper.md` there.)

## Things you can ask for

Your agent can do any of these. Ask in your own words; the examples are only starting points.

**Research**
- "Run a research session." (It works the ranked to-do list, the most useful jobs first.)
- "Do the next 10 tasks without checking with me each time."
- "Find Grandpa Bill's parents." / "Go back another generation on the Smith side."
- "Prove the link between Mary Jones and her father." / "Is it true we're related to ...?"
- "Look for military service for everyone who could have served." / "Find his draft card / pension file."
- "Look for obituaries, wills, land records or court cases for the Bells."
- "Look for immigration records: when did the Kleins come over, and on what ship?"
- "Check the cards rated Lead and see which ones records can prove."

**Pictures and stories**
- "Put a picture of the proving record on every Solid card."
- "Find old maps, paintings and photos of the places and times they lived."
- "Write fuller stories from the records for my great-grandparents."
- "Add this photo of Grandma to her card." (Upload it to the `inbox/` folder first.)
- "Add what I remember about my grandfather to his card." (Then tell it.)
- "Add a story to the Facts tab about ..."

**The map and the Military tab**
- "Add map stops for every place they lived." / "Show his route through the war on the map."
- "Give Uncle Joe a card with his Navy story; he's my grandfather's brother." (Relatives off the direct line
  get their own cards, opened from their parents' cards.)

**The site itself**
- "Change the site's title to ..." / "Change the welcome line." / "Name the side switch 'Dad's side' and 'Mom's side'."
- "Change the colours of the family lines."
- "Turn off the war title cards on the map." / "Turn off the war shading."
- "Show living relatives' birth dates to the family." (Off by default.)
- "Change the site password."
- "Import my Ancestry tree." (Export it as a GEDCOM file and put it in `inbox/`.)

**Checking up**
- "What's new on the site?" / "How many ancestors are proven so far?" / "What would help most next?"

## More than one agent?

You can use several (say Claude for editing and Muse for FamilySearch). Connect each to your `family-tree`
repo if it can use GitHub. If one can't, make a shared Google Drive folder for it to save its finds in, and ask
the agent that edits the repo to pick them up each session. When something breaks or a step doesn't match
what an agent sees, it's expected to work it out and fix the kit in your repo, and tell you what it changed.

## What you need to know

- **Your data stays private.** It lives in your private `family-tree` repository. The public `family-site`
  repository only ever holds the encrypted website; nobody can read it without the password.
- **The agent proves things before it calls them proven.** Every parent link is rated Confirmed, Solid,
  Not yet proven or Lead, to the standard professional genealogists use. Online family trees count as leads
  until records back them up.
- **Research accounts.** FamilySearch (familysearch.org) is free and the best place to start: make an account
  and sign your agent in if it works in a browser. Ancestry.com is the best paid site, worth a month later
  when the free sources run out; many public libraries offer it free.
- **Already have a tree?** Tell your agent. An Ancestry tree can be exported (Trees → your tree → Tree
  Settings → Export tree) and the file dropped into the `inbox/` folder.
- **Adding things yourself.** Photos, documents or notes: upload them to the `inbox/` folder of `family-tree`
  on github.com (Add file → Upload files). Your agent takes it from there.

## What's in here

| folder or file | what it is |
|---|---|
| `SETUP.md` | the setup steps, written for the agent |
| `AGENTS.md` | the research loop, the proof standard, how to write cards |
| `DATA.md` | every column of every data file |
| `data/` | the tree: people, sources, places, events, military service, pictures, news |
| `inbox/` | drop files here; they're taken in on the next publish |
| `research/` | the ranked task list and the research log |
| `prompts/` | a ready prompt for browser-only helpers |
| `examples/sample/` | a small made-up tree showing every file filled in |
| `site/`, `tools/`, `.github/` | the website and the scripts that build and publish it |
