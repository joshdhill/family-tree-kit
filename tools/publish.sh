#!/bin/bash
# Copy the built site (site_out/) into the public site repo and push it. The GitHub Action runs this.
# Needs SITE_TOKEN (a token that can write to the site repo) and SITE_REPO (owner/name).
set -euo pipefail
if [ ! -f site_out/index.html ]; then echo "Nothing built, nothing to publish."; exit 0; fi
if [ -z "${SITE_TOKEN:-}" ]; then
  echo "::error::The SITE_TOKEN secret is not set. See README.md, step 3."; exit 1; fi
dir=$(mktemp -d)
url="${SITE_GIT_URL:-https://x-access-token:${SITE_TOKEN}@github.com/${SITE_REPO}.git}"   # SITE_GIT_URL only for testing
if ! git clone --depth 1 "$url" "$dir" 2>/dev/null; then
  echo "::error::Could not open the site repo ${SITE_REPO}. Check that it exists, and that SITE_TOKEN has not expired and can write to it (README.md, step 3)."; exit 1; fi
# replace the old site, keeping the repo's own README and custom domain
find "$dir" -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md ! -name CNAME -exec rm -rf {} +
cp -r site_out/. "$dir"/
cd "$dir"
git add -A
if git diff --cached --quiet; then echo "The site is already up to date."; exit 0; fi
git -c user.name="family-tree-bot" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" commit -q -m "Update the family tree site"
git push -q origin HEAD
owner=${SITE_REPO%%/*}; name=${SITE_REPO#*/}
echo "Published. The site: https://${owner,,}.github.io/${name}/ (GitHub Pages takes a minute or two)."
