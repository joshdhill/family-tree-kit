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

> Read AGENTS.md in my family-tree repo and run a research session.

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
