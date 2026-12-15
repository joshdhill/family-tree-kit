# Setup, for the agent

The owner asked you to set up their family-tree site from this kit. Do all of it yourself. The owner should only
have to do three things: sign you in to GitHub (and FamilySearch, if you'll research there), answer your
questions, and approve your first research results. Don't hand them steps you can do.

## 1. Ask the owner (one message)

1. **A password** the family will type to open the site. If it's short or common (under 8 characters, or like
   `test123`, `password1`, `smithfamily`), say once that it's easy to guess and suggest something like
   `grandma-pie-77`; then use whatever they choose.
2. **Their full name and birth year.**
3. **Their parents and grandparents**: full names (women's maiden names too), the name each went by if
   different ("Tommy", "Doug"), **living or died** for each, and any birth and death dates and places they
   know. If they skip living-or-died, ask once more for just that; if still unknown, leave it blank (the
   site then shows anyone born under 100 years ago as living).
4. **Living relatives on the site**: may their birth dates and places show to people with the password? The
   default is no: living people show by name only.
5. **An existing tree?** FamilySearch, Ancestry (a GEDCOM export), a family Bible, a relative's write-up.

Use the repo names `family-tree` (private) and `family-site` (public) unless they're taken or the owner asks
otherwise. In the steps below, OWNER is the owner's GitHub user name. If you use other repo names, substitute
them everywhere; the site's address is `https://OWNER.github.io/SITE-REPO-NAME/` (user name in lower case).

## 2. Pick your path

- **Path A** if you can run commands in a terminal **and** `gh auth status` says you're signed in to the
  owner's GitHub account (or the owner is at the computer to approve `gh auth login --web`).
- **Path B** otherwise. Browser agents such as Muse use path B even if they also have a terminal.

## Path A: a terminal with the GitHub CLI

1. `gh auth status`. If it isn't signed in: `gh auth login --web`, and the owner approves the code in their
   browser.
2. The tree repo, from this template:
   ```bash
   gh repo create family-tree --private --template joshdhill/family-tree-kit --clone
   cd family-tree        # if it's empty, wait ten seconds and git pull
   ```
3. Everything else: the site repo, Pages, the publishing key, the password and the first publish:
   ```bash
   bash tools/setup.sh --password "THE PASSWORD"        # --site other-name if family-site is taken
   ```
4. Start the tree (section 3 below), then:
   ```bash
   python3 tools/check.py --fix && python3 tools/tasks.py
   git add -A && git commit -m "Start the tree" && git pull --rebase && git push
   gh run watch
   ```
5. Finish with section 4 below.

## Path B: a web browser

The owner signs you in to github.com first. Use the direct links below: GitHub's menus move around, and in a
narrow window Settings, Actions and "Add file" hide behind **…** or "More items". Leave every option these steps
don't mention at its default (for example the hash-algorithm choice on the new-repository form).

The "Publish the family tree" action runs on every change to the tree repo, including the moment it's
created, so you'll see runs during setup. Green (nothing to publish yet) and red (not connected yet) are both
normal until step 7. Run status lags; reload.

1. **Tree repo.** https://github.com/joshdhill/family-tree-kit/generate → Owner: the owner's account; name
   `family-tree`; visibility **Private** (the visibility control starts on Public; change it). **Create
   repository**, and wait for it to finish copying.
2. **Site repo.** https://github.com/new → name `family-site`; **Public**; turn **on** the **Add README**
   switch (without a README there's no `main` branch, and Pages can't be turned on). **Create repository**.
   Then https://github.com/OWNER/family-site/settings/pages → Source **Deploy from a branch** → Branch
   **main** (the folder box appears after you pick it) → **/ (root)** → **Save**. Ignore custom domain and HTTPS.
   Forgot the README? On the empty repo's page use "creating a new file", name it `README.md`, commit, then
   set up Pages.
3. **Password and site name.** https://github.com/OWNER/family-tree/settings/secrets/actions/new → Name
   `SITE_PASSWORD`, Secret: the password → **Add secret**. (This link is the *repository* secret form. The
   Secrets page also shows "Environment secrets"; don't use those.) Then
   https://github.com/OWNER/family-tree/settings/variables/actions/new → Name `SITE_REPO`, Value
   `OWNER/family-site` → **Add variable**.
4. **Make the publishing key.** https://github.com/OWNER/family-tree/actions/workflows/publish.yml → **Run
   workflow** → **Run workflow** (it asks twice). Wait for its green check (about a minute; reload). That run
   creates `PUBLISH-KEY.txt` in the tree repo.
5. **Connect the repos.** Open https://github.com/OWNER/family-tree/raw/main/PUBLISH-KEY.txt (GitHub may add a
   token to the address; that's fine). The page is one line starting `ssh-ed25519 ` and ending
   `family-tree-publisher`; it may wrap on screen. Take it from the page text, not a screenshot. Then
   https://github.com/OWNER/family-site/settings/keys/new → Title `family tree publisher`; Key: the whole
   line; tick **Allow write access** → **Add key**. (GitHub suggests GitHub Apps instead; ignore that. A
   deploy key is right here, and it never expires.) "Key is invalid" means a character is off; read it again.
6. **Start the tree.** https://github.com/OWNER/family-tree/new/main/inbox → file name `people.csv` →
   type the rows (section 3 below) → **Commit changes** (it asks twice). If the editor doesn't wrap long
   lines, switch "No wrap" to "Soft wrap" to check them.
7. **Check it published.** https://github.com/OWNER/family-tree/actions → wait for the newest run's green
   check. Then open `https://OWNER.github.io/family-site/` (user name in lower case). Pages takes a minute or
   two after the run; if you see the README, a 404 or an older tree, wait and reload. Sign in with the
   password; tap a few people.
8. Finish with section 4 below.

## 3. The first people

One row per person, **the owner first** (the first person becomes the center of the tree):
```
id,name,short,sex,father,mother,status,living,born_date,born_place,died_date,died_place,sources
,Sam Ashford,,m,David Ashford,Karen Bell Ashford,Confirmed,yes,1990,,,,family
,David Ashford,Dave Ashford,m,Robert Lee Ashford Sr.,Ruth Miller Ashford,Confirmed,yes,1960,"Dayton, Ohio",,,family
,Robert Lee Ashford Sr.,,m,,,Confirmed,no,3 Mar 1931,"Dayton, Montgomery Co., Ohio",2009,"Dayton, Montgomery Co., Ohio",family
```
- `id`: blank. `father`, `mother`: the parent's `name`, exactly as written in the parent's own row.
- `name`: full legal name with any suffix (`Jr.`, `Sr.`), no nickname, no quotation marks. Women: given
  names, maiden surname, married surname (`Ruth Miller Ashford`). `short`: the name they went by, or blank.
- `sex`: `m` or `f`. `living`: `yes`, `no` or blank (section 1, question 3).
- Write everything the owner told you, for everyone; the site hides living people's details unless the owner
  said yes to question 4.
- `status`: `Confirmed` for the owner, parents and grandparents (family knowledge); `Lead` for anyone older.
  `sources`: `family` (already in the kit).
- Dates like `14 Feb 1850`, `1850`, `about 1850` (not 1850-02-14). Places smallest to largest, as much as is
  known: `Xenia, Greene Co., Ohio` or just `Ohio`. Quote any cell that contains a comma.

**Site settings** live in `data/site.json` (edit: https://github.com/OWNER/family-tree/edit/main/data/site.json,
or in the repo with a terminal). The title is "The SURNAME family" from the owner's surname unless you set
`"title"`. If the owner said yes to question 4, set `"living": "full"`. Other keys: DATA.md.

## 4. After setup: show the owner, then research in batches

1. **Tell the owner** the address and that their password opens it. Mention that each family member's
   browser remembers the password after the first time, and that a new version can take a couple of minutes
   (and a reload) to appear.
2. **Show them the menu** in README.md, "Things you can ask for", so they know what they can ask you to do.
3. **First research batch, with approval.** Run `research/tasks.csv`'s top 4 open tasks (AGENTS.md section 3;
   browser agents: `prompts/web-helper.md`). Before writing anything to the tree, show the owner a short table:
   person, what you found, the proposed rating, and the record links. Apply what they approve, publish, and
   tell them what changed on the site.
4. **Then offer bigger batches**: "Shall I do the next 6 the same way?" If the owner says to go ahead
   without checking each time, work in batches of 4 to 6 (8 at most: bigger batches cut corners), and after each one send a two-line summary (what's
   new on the site, what's next). Stop and ask whenever something would cut a link or change a Confirmed
   person.

## When publishing fails

Open the failed run (https://github.com/OWNER/family-tree/actions); the last lines say what's wrong.

- **"No way to publish yet"**: the `SITE_PASSWORD` secret is missing (path B step 3), or the action hasn't run
  since (step 4).
- **"Could not write to the site repo"**: the deploy key isn't on the site repo, isn't exact, or lacks write
  access (step 5); or `SITE_REPO` names the wrong repo. With a terminal, `bash tools/setup.sh --password "..."`
  fixes all of these.
- **An ERROR from the data check**: fix the data file it names (AGENTS.md, section 15) and commit again.

## Changing the password

1. https://github.com/OWNER/family-tree/settings/secrets/actions → `SITE_PASSWORD` → Update → the new password.
   (Terminal: `gh secret set SITE_PASSWORD`.)
2. https://github.com/OWNER/family-tree/actions/workflows/publish.yml → **Run workflow**. Because the password
   changed, this run makes a new publishing key and its publish step fails; that's expected. (Path A setups
   use a different key and skip to step 4.)
3. https://github.com/OWNER/family-site/settings/keys → delete the old key, then add the new line from
   `PUBLISH-KEY.txt` as in path B step 5.
4. Run the workflow again. Tell the owner; family members' browsers will ask for the new password.
