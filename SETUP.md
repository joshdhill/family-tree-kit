# Setup, for the agent

The owner asked you to set up their family-tree site from this kit. Do all of it yourself. The owner should only
have to do three things: sign you in to their GitHub account, tell you the password the family will type, and
answer questions about their family. Don't hand them steps you can do.

Before you start, ask the owner (in one message):
1. The password the family will use to open the site (anything memorable; they'll share it with relatives).
2. Their full name, the year they were born, and where they live (state or country).
3. Their parents' and grandparents' full names (women's maiden names), birth and death years and places, as far
   as they know them.
4. Whether they already have a tree anywhere: FamilySearch, Ancestry (a GEDCOM export), a family Bible or a
   relative's write-up.

Then follow **path A** if you can run commands in a terminal, or **path B** if you work in a web browser.

---

## Path A: an agent with a terminal (Claude Code, Codex, Gemini CLI, Cursor ...)

1. **GitHub CLI.** Check `gh --version`. If it's missing, install it (https://cli.github.com). Check
   `gh auth status`; if it isn't signed in, run `gh auth login --web` and tell the owner to approve the
   code it shows in their browser. That's their only GitHub step.
2. **Their tree repo, from this template** (private):
   ```bash
   gh repo create family-tree --private --template joshdhill/family-tree-kit --clone
   cd family-tree
   ```
   If the clone is empty, wait ten seconds and `git pull` (GitHub copies the template in the background).
   If the name is taken, pick another (`smith-family-tree`).
3. **Everything else in one command**: the public site repo, GitHub Pages, the deploy key, the password secret
   and the first publish:
   ```bash
   bash tools/setup.sh --password "THE PASSWORD"
   ```
   It prints the site's address. Use `--site other-name` if `family-site` is taken.
4. **Start the tree** with what the owner told you: AGENTS.md, section 11. Then:
   ```bash
   python3 tools/check.py --fix && python3 tools/tasks.py
   git add -A && git commit -m "Start the tree" && git push
   gh run watch          # wait for the green check, about two minutes
   ```
5. **Tell the owner** the site address and that their password opens it, then start the research loop
   (AGENTS.md, section 3), beginning with their great-grandparents.

## Path B: an agent in a web browser (Muse, Claude in Chrome, ChatGPT agent ...)

Make sure you're signed in to github.com as the owner (ask them to sign you in if not). GitHub may ask the
owner to confirm their password or a two-factor code when you create the token in step 3; tell them that's
expected. Everything else is clicks.

1. **Their tree repo.** Open https://github.com/joshdhill/family-tree-kit → green **Use this template** →
   **Create a new repository**. Owner: the owner's account. Name: `family-tree`. Choose **Private**.
   Click **Create repository**.
2. **The site repo.** Top-right **+** → **New repository**. Name: `family-site`. Choose **Public**. Tick
   **Add a README file**. Click **Create repository**. Then in `family-site`: **Settings** → **Pages** →
   Source **Deploy from a branch** → Branch **main**, folder **/ (root)** → **Save**.
3. **A token that lets the tree publish to the site.** Open https://github.com/settings/personal-access-tokens/new.
   Token name `family site publisher`. Expiration: the longest offered (or "No expiration" if offered).
   Repository access: **Only select repositories** → `family-site`. Permissions → Repository permissions →
   **Contents: Read and write**. Click **Generate token** and copy it (it's shown once).
4. **Secrets.** In `family-tree`: **Settings** → **Secrets and variables** → **Actions** →
   **New repository secret**: name `SITE_TOKEN`, value the token. Again: name `SITE_PASSWORD`, value the
   password. If you named the site repo something other than `family-site`, open the **Variables** tab →
   **New repository variable**: `SITE_REPO` = `owner/site-repo-name`.
5. **Start the tree.** Write the owner, then their parents and grandparents, as CSV rows in the people format
   (DATA.md, or `prompts/web-helper.md` for the short version). **The owner's own row comes first**: the first
   person becomes the center of the tree. Living people get only id, name, sex, father, mother and status;
   the owner's parents and grandparents they knew are `Confirmed` with source `family`. In `family-tree` open
   the `inbox` folder → **Add file** → **Create new file** → name it `people.csv` → paste the rows (header
   first) → **Commit changes**. Do the same for `sources.csv` (at least the row
   `family,Family knowledge,,`).
6. **Check it published.** Open the **Actions** tab of `family-tree`. Within two or three minutes the newest
   run should have a green check. Then open `https://OWNER.github.io/family-site/` (the owner's GitHub name in
   lower case) and sign in with the password.
7. **Tell the owner** the address and start researching: `prompts/web-helper.md` describes what to look for
   and the exact CSV formats; upload what you find to `inbox/` the same way (one file per type: `people.csv`,
   `sources.csv`, `events.csv`, `military.csv`, `pictures.csv` with the images, `findings.csv`, `news.csv`).
   Each upload publishes itself.

## Afterwards

- Any agent can do research sessions from now on. With a terminal: "Read AGENTS.md and run a research
  session" in the `family-tree` repo. In a browser: give it `prompts/web-helper.md`.
- The site rebuilds itself on every change to `family-tree`. No one needs to touch `family-site`.

## When publishing fails

Open the failed run in the **Actions** tab; the last lines say what's wrong.

- **"No way to publish" / "SITE_PASSWORD secret is not set"**: a secret is missing; redo path A step 3 or path B
  step 4.
- **"Could not open the site repo"**: the site repo was renamed or deleted, or the token expired (path B only;
  tokens last up to a year). Make a new token (path B step 3) and update `SITE_TOKEN`, or, with a terminal,
  run `bash tools/setup.sh --password "..."` once to switch to a deploy key that never expires.
- **An ERROR from the data check**: fix the data file it names (AGENTS.md, section 15) and push again.
- **The site shows an old version**: GitHub Pages can take a few minutes; reload without the cache.
