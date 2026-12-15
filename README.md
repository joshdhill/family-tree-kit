# Family tree kit

A private, password-protected family-tree website that an AI agent of your choice can research and keep up to
date for you. It has:

- **Tree**: a wheel of your ancestors, coloured by family line. Tap anyone to read their story and see their
  records.
- **Map**: press play to watch your family's lives and moves through the years, with wars marked in red.
- **Facts**: how many ancestors are proven, the newest finds, standout stories.
- **Military**: everyone who served, war by war.
- **Slideshow**: a full-screen show of their stories and pictures, for the TV.

You keep two repositories on GitHub: a **private** one with your data (this kit), where your agent works, and a
**public** one that only ever holds the encrypted website. Nobody can read the site without your password.

---

## Setup (about 15 minutes, once)

You need a free GitHub account (github.com). Every step is clicks on github.com; no software to install.

### 1. Make your private copy

1. Open this kit's page on GitHub and click the green **Use this template** button → **Create a new repository**.
2. Name it `family-tree`, choose **Private**, and click **Create repository**.

### 2. Make the public site repository

1. On github.com, click **+** (top right) → **New repository**.
2. Name it `family-site`, choose **Public**, tick **Add a README file**, and click **Create repository**.
3. In `family-site`, open **Settings** → **Pages** (left side). Under "Build and deployment", set **Source** to
   **Deploy from a branch**, **Branch** to **main** and **/ (root)**, and click **Save**.

### 3. Connect the two (a token and a password)

1. Make a token that lets your private repo publish to the site repo. Open
   https://github.com/settings/personal-access-tokens/new (or: your picture → Settings → Developer settings →
   Personal access tokens → Fine-grained tokens → Generate new token).
   - Token name: `family site publisher`
   - Expiration: the longest it offers (you'll renew it once a year; the publish step tells you when)
   - Repository access: **Only select repositories** → pick `family-site`
   - Permissions → Repository permissions → **Contents** → **Read and write**
   - Click **Generate token** and copy it.
2. In your private `family-tree` repo, open **Settings** → **Secrets and variables** → **Actions** →
   **New repository secret**, and add two secrets:
   - Name `SITE_TOKEN`, value: the token you just copied.
   - Name `SITE_PASSWORD`, value: the password your family will type to open the site.

(Only if you named the site repo something other than `family-site`: on the same page, open the
**Variables** tab and add `SITE_REPO` = `yourname/your-site-repo`.)

### 4. Connect your AI agent

**An agent that can work in a GitHub repo** (Claude Code, Codex, Gemini CLI, Cursor, GitHub Copilot's coding
agent, or any agent with a GitHub connection): give it access to your private `family-tree` repo and say:

> Read AGENTS.md and start my family tree.

It will ask you about yourself, your parents and grandparents, and whether you already have a tree somewhere.
After that, any time you want more research done:

> Read AGENTS.md and run a research session.

**An agent that only works in a browser or chat** (for example Muse, if yours can't reach GitHub): it can
still do the research. Give it the prompt in `prompts/web-helper.md` with a few tasks from
`research/tasks.csv`. It answers with small CSV tables; save them as `.csv` files and upload them to the
`inbox/` folder (open the folder on github.com → **Add file** → **Upload files** → **Commit changes**). The
site takes them in by itself.

You can use several agents on the same tree: one that edits the repo, and helpers that research in the browser.
They coordinate through the task list and research log in `research/`.

### 5. Already have a tree?

If you have a GEDCOM file (Ancestry: Trees → your tree → Tree Settings → **Export tree**; RootsMagic,
Family Tree Maker, MyHeritage and others: File → Export → GEDCOM), upload it to `inbox/`. It becomes the
starting tree, with every link marked as a lead until records prove it. Or just tell your agent where your tree
is.

### 6. Open your site

About two minutes after any change, your site is at **https://YOUR-GITHUB-NAME.github.io/family-site/**.
Share that address and the password with your family.

To see whether a publish worked, open your `family-tree` repo's **Actions** tab: a green check means it's live;
a red X means something needs fixing (click it; the last lines say what).

---

## Research accounts

- **FamilySearch** (familysearch.org) is the place to start: free, with the largest collection of free record
  images anywhere. Make a free account and, if your agent works in a browser, sign it in.
- **Ancestry.com** is the best paid site for American records, worth a month's subscription later when the free
  sources run out on a question that matters. Many public libraries have it free on their computers.

## What's in here

| folder or file | what it is |
|---|---|
| `AGENTS.md` | everything an AI agent needs: the research loop, the proof standard, how to write cards |
| `DATA.md` | every column of every data file |
| `data/` | your tree: people, sources, places, events, military service, pictures, news |
| `inbox/` | drop files here (CSV, GEDCOM, record images); they're taken in on the next publish |
| `research/` | the ranked task list and the research log |
| `prompts/` | a ready prompt for browser-only helpers |
| `examples/sample/` | a small made-up tree showing every file filled in |
| `site/`, `tools/`, `.github/` | the website and the scripts that build and publish it; no need to touch them |

## Renewing the token

When the token expires, the publish step fails with "Could not open the site repo". Make a new token
(step 3.1) and replace the `SITE_TOKEN` secret (Settings → Secrets and variables → Actions → `SITE_TOKEN` →
Update).
