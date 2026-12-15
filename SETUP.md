# Setup, for the agent

The owner asked you to set up their family-tree site from this kit. Do all of it yourself. The owner should only
have to do three things: sign you in to their GitHub account, tell you the password the family will type, and
answer questions about their family. Don't hand them steps you can do.

Before you start, ask the owner (in one message):
1. The password the family will use to open the site (anything memorable; they'll share it with relatives).
2. Their full name.
3. For each parent and grandparent: full name (women's maiden names too), the name they went by if different
   ("Tommy", "Doug"), whether they are **living or have died**, and whatever they know of birth and death dates
   and places. Partial is fine: write what's known and leave the rest blank.
4. Whether they already have a tree anywhere: FamilySearch, Ancestry (a GEDCOM export), a family Bible or a
   relative's write-up.

Use the repo names `family-tree` (private) and `family-site` (public) unless the owner asks otherwise or a name
is taken. **If you use other names**, the site's address is `https://OWNER.github.io/SITE-REPO-NAME/`, and the
`SITE_REPO` variable is required (path B step 3; path A's `--site` option sets it). Nothing else needs changing:
the kit's own files keep saying `family-tree` and `family-site`, and that's fine.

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

The owner signs you in to github.com first (signed out, GitHub hides the "Use this template" button). After
that everything is clicks and typing; you never copy a secret out of GitHub. You type only two things: the
password, and one line of text that you read from a file (step 5). Use a wide browser window: in a narrow one
GitHub hides **Settings** under **…** / "More items" and "Add file" under **…**.

GitHub runs the "Publish the family tree" action on every change to the tree repo, including the moment you
create it. Runs during setup may be green (nothing to publish yet) or red (not connected yet); both are
expected until step 7. A run's status can lag; reload the page.

1. **Their tree repo.** Open https://github.com/joshdhill/family-tree-kit → green **Use this template** →
   **Create a new repository**. Owner: the owner's account. Repository name: `family-tree`. Open the
   visibility dropdown (it starts on **Public**) and choose **Private**; this repo holds the family's data.
   Leave "Include all branches" off and anything else at its default. **Create repository**.
2. **The site repo.** Top-right **+** → **New repository**. Name: `family-site`. Visibility **Public**. Turn
   **on** the **Add a README** switch (without it the repo has no `main` branch and Pages can't be turned on).
   **Create repository**. Then in `family-site`: **Settings** → **Pages** → Source **Deploy from a branch** →
   Branch **main**, folder **/ (root)** → **Save**.
   If you created it without a README: on the empty repo's page click "creating a new file", name it
   `README.md`, type one line, commit, then do the Pages step.
3. **The password and the site repo's name.** In `family-tree`: **Settings** → in the left sidebar,
   **Secrets and variables** (under "Security") → **Actions**. On the **Secrets** tab (repository secrets, not
   environment, Dependabot or Codespaces): **New repository secret**, name `SITE_PASSWORD`, value the password →
   **Add secret**. Then the **Variables** tab → **New repository variable**: name `SITE_REPO`, value
   `OWNER/family-site` (the owner's GitHub name and the site repo's name) → **Add variable**.
4. **Make the publish key.** In `family-tree`: **Actions** tab → **Publish the family tree** (left) →
   **Run workflow** → **Run workflow** (a button, then a confirm button). This is the same action that
   publishes the site; on its first run after the password is set, it also makes the key. Wait for the green
   check (about a minute; reload). The repo's front page then shows a new file, `PUBLISH-KEY.txt`.
5. **Connect the two repos.** Open `PUBLISH-KEY.txt` and click **Raw** (on narrow windows, under **…**). The
   page shows only the key: one line starting `ssh-ed25519 ` and ending `family-tree-publisher`. Read it from
   the page text, not a screenshot. Then in `family-site`: **Settings** → **Deploy keys** → **Add deploy key**.
   Title `family tree publisher`; Key: the whole line; tick **Allow write access** → **Add key**. If GitHub
   says "Key is invalid", a character is off: read the raw page again. (This key is public and safe to show;
   it never expires.)
6. **Start the tree.** In `family-tree` open the `inbox` folder → **Add file** → **Create new file** → name it
   `people.csv` → type the rows → **Commit changes**. Use this header (other columns from `DATA.md` are
   optional; leave them out) and one row per person, **the owner first** (the first person becomes the
   center of the tree, and the site is titled after their surname):
   ```
   id,name,short,sex,father,mother,status,living,born_date,born_place,died_date,died_place,sources
   ,Sam Ashford,,m,David Ashford,Karen Bell Ashford,Confirmed,yes,,,,,family
   ,David Ashford,Dave Ashford,m,Robert Lee Ashford Sr.,Ruth Miller Ashford,Confirmed,yes,1960,"Dayton, Ohio",,,family
   ,Robert Lee Ashford Sr.,,m,,,Confirmed,no,3 Mar 1931,"Dayton, Montgomery Co., Ohio",2009,"Dayton, Montgomery Co., Ohio",family
   ```
   - `id`: leave blank. `father`, `mother`: the parent's `name` exactly as written in the parent's own row.
   - `name`: full legal name with any suffix (`Jr.`, `Sr.`), no nickname and no quotation marks. Spell out an
     initial if the owner knows the name. Women: given names, maiden surname, married surname
     (`Ruth Miller Ashford`). `short`: the name they went by (`Dave Ashford`), or blank.
   - `sex`: `m` or `f` (from what the owner said; ask if unsure).
   - `living`: `yes` or `no` for everyone (ask the owner if they didn't say). Blank means "work it out", and
     anyone born less than 100 years ago with no death information is then treated as living.
   - Write everything the owner told you, even for living people: the site hides living people's dates and
     places by itself.
   - `status`: `Confirmed` for the owner's parents and grandparents (family knowledge); `Lead` for anyone older.
     `sources`: `family` (already in `data/sources.csv`).
   - Dates like `14 Feb 1850`, `1850` or `about 1850`. Places smallest to largest, as much as is known:
     `Xenia, Greene Co., Ohio`, or just `Ohio`. Put quotes around any cell with a comma in it.
7. **Check it published.** **Actions** tab: wait for the newest run's green check. Then open
   `https://OWNER.github.io/family-site/` (the owner's GitHub name in lower case). GitHub Pages takes a minute
   or two after the run: if you see the site repo's README or a 404, wait and reload. Sign in with the
   password and tap a few people. (The browser remembers the password afterwards.)
8. **Tell the owner** the address, and start researching with `prompts/web-helper.md` (it explains the task
   list, the file formats and the order to upload). To rename the site, edit `data/site.json` (pencil icon)
   and set `"title"`.

## Afterwards

- Any agent can do research sessions from now on. With a terminal: "Read AGENTS.md and run a research
  session" in the `family-tree` repo. In a browser: give it `prompts/web-helper.md`.
- The site rebuilds itself on every change to `family-tree`. No one needs to touch `family-site`.

## Changing the password

The owner may ask for a new password, or you may see a warning on a publish run that the password is a
placeholder or too easy to guess (tell the owner and ask for a real one; never invent one yourself).

1. In `family-tree`: **Settings** → **Secrets and variables** → **Actions** → `SITE_PASSWORD` → pencil
   (Update) → the new password → **Update secret**. (With a terminal: `gh secret set SITE_PASSWORD`.)
2. **Actions** → **Publish the family tree** → **Run workflow**. Because the password changed, this run makes a
   new publish key and its publish step fails; that's expected.
3. In `family-site`: **Settings** → **Deploy keys** → delete the old key, then add the new line from
   `PUBLISH-KEY.txt` exactly as in path B step 5. (With a terminal, path A sets the key up differently and
   needs no step 3.)
4. **Run workflow** again; it publishes with the new password. Tell the owner, and remind them that family
   members who ticked "Remember on this device" will be asked for the new one.

## When publishing fails

Open the failed run in the **Actions** tab; the last lines say what's wrong.

- **"No way to publish yet"**: the `SITE_PASSWORD` secret is missing (path B step 3), or the action hasn't run
  since it was added (step 4).
- **"Could not write to the site repo"**: the deploy key isn't on the site repo yet, isn't exact, or lacks
  write access (path B step 5); or the site repo was renamed (set the `SITE_REPO` variable). With a terminal,
  `bash tools/setup.sh --password "..."` fixes all of these at once.
- **The password was changed**: see "Changing the password" above.
- **An ERROR from the data check**: fix the data file it names (AGENTS.md, section 15) and commit again.
- **The site shows an old version**: GitHub Pages can take a few minutes; reload without the cache.
