# Setup, for the agent

The owner asked you to set up their family-tree site from this kit. Do all of it yourself. The owner should only
have to do three things: sign you in to their GitHub account, tell you the password the family will type, and
answer questions about their family. Don't hand them steps you can do.

Before you start, ask the owner (in one message):
1. The password the family will use to open the site (anything memorable; they'll share it with relatives).
2. Their full name.
3. Their parents' and grandparents' full names (women's maiden names too), and whatever they know of birth
   and death dates and places. Partial is fine: write what's known, leave the rest blank, and for anyone who
   has died say so even without a date.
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

The owner signs you in to github.com first (signed out, GitHub hides the "Use this template" button). After
that everything is clicks and typing; you never need to copy a secret out of GitHub. You type only two things:
the password, and one line of text that you read from a file (step 5).

1. **Their tree repo.** Open https://github.com/joshdhill/family-tree-kit → green **Use this template** →
   **Create a new repository**. Owner: the owner's account. Name: `family-tree`. **Private**.
   **Create repository**.
2. **The site repo.** Top-right **+** → **New repository**. Name: `family-site`. **Public**. Tick
   **Add a README file**. **Create repository**. Then in `family-site`: **Settings** → **Pages** → Source
   **Deploy from a branch** → Branch **main**, folder **/ (root)** → **Save**.
3. **The password.** In `family-tree`: **Settings** → **Secrets and variables** → **Actions** →
   **New repository secret**: name `SITE_PASSWORD`, value the password → **Add secret**. If you named the site
   repo anything other than `family-site`, open the **Variables** tab → **New repository variable**:
   `SITE_REPO` = `owner/site-repo-name`.
4. **Make the publish key.** In `family-tree`: **Actions** tab → **Publish the family tree** (left) →
   **Run workflow** → **Run workflow**. Wait for the green check (about a minute; reload the page). The run
   creates a file `PUBLISH-KEY.txt` in the repo.
5. **Connect the two repos.** Open `PUBLISH-KEY.txt` in `family-tree` and click **Raw**, so the page shows only
   the key: one line starting `ssh-ed25519`. Read it from the page text (not from a screenshot) so every
   character is exact. Then in `family-site`: **Settings** → **Deploy keys** → **Add deploy key**. Title
   `family tree publisher`; Key: type the whole line; tick **Allow write access** → **Add key**. (This key is
   public and safe to show; it never expires.)
6. **Start the tree.** In `family-tree` open the `inbox` folder → **Add file** → **Create new file** → name it
   `people.csv` → type the rows below → **Commit changes**. Use this header and one row per person, **the
   owner first** (the first person becomes the center of the tree and the site is titled after their
   surname):
   ```
   id,name,sex,father,mother,status,living,born_date,born_place,died_date,died_place,sources
   ,Sam Ashford,m,David Ashford,Karen Bell Ashford,Confirmed,yes,,,,,family
   ,David Ashford,m,Robert Lee Ashford,Ruth Miller Ashford,Confirmed,yes,1960,"Dayton, Ohio",,,family
   ,Robert Lee Ashford,m,,,Confirmed,no,3 Mar 1931,"Dayton, Montgomery Co., Ohio",2009,"Dayton, Montgomery Co., Ohio",family
   ```
   - Leave `id` blank. In `father` and `mother` write the parent's full name exactly as in their own row.
   - Women: given names, maiden surname, married surname (`Ruth Miller Ashford`).
   - Write everything the owner told you, for everyone. The site hides living people's dates and places
     itself. `living`: `yes`, `no` (died, even if the date is unknown) or blank if unsure.
   - `status`: `Confirmed` for the owner's parents and grandparents they knew; `Lead` for anyone older.
     `sources`: `family` (already in `data/sources.csv`).
   - Dates like `14 Feb 1850`, `1850` or `about 1850`. Places smallest to largest: `Goodrich, Polk Co., Texas`.
     Put quotes around any cell with a comma.
7. **Check it published.** **Actions** tab: the newest run should get a green check in two or three minutes.
   (A red run from before step 5 is expected; ignore it.) Open `https://OWNER.github.io/family-site/` (the
   owner's GitHub name in lower case), sign in with the password, and tap a few people.
8. **Tell the owner** the address and start researching with `prompts/web-helper.md`. Put what you find in
   `inbox/` the same way, one file per type (`people.csv`, `sources.csv`, `events.csv`, `military.csv`,
   `pictures.csv`, `findings.csv`, `news.csv`). Images: **Add file** → **Upload files**. Each commit publishes
   itself. To rename the site, edit `data/site.json` (pencil icon) and set `"title"`.

## Afterwards

- Any agent can do research sessions from now on. With a terminal: "Read AGENTS.md and run a research
  session" in the `family-tree` repo. In a browser: give it `prompts/web-helper.md`.
- The site rebuilds itself on every change to `family-tree`. No one needs to touch `family-site`.

## When publishing fails

Open the failed run in the **Actions** tab; the last lines say what's wrong.

- **"No way to publish yet"**: the `SITE_PASSWORD` secret is missing (path B step 3), or the action hasn't run
  since it was added (step 4).
- **"Could not write to the site repo"**: the deploy key isn't on the site repo yet, isn't exact, or lacks
  write access (path B step 5); or the site repo was renamed (set the `SITE_REPO` variable). With a terminal,
  `bash tools/setup.sh --password "..."` fixes all of these at once.
- **The password was changed**: delete `PUBLISH-KEY.txt` and the `.publish` folder in `family-tree` and the
  old deploy key in `family-site`, run the action again (step 4), and add the new key (step 5).
- **An ERROR from the data check**: fix the data file it names (AGENTS.md, section 15) and commit again.
- **The site shows an old version**: GitHub Pages can take a few minutes; reload without the cache.
