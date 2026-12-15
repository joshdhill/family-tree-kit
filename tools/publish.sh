#!/bin/bash
# Copy the built site (site_out/) into the public site repo and push it. The GitHub Action runs this.
# Needs SITE_DEPLOY_KEY (made by tools/setup.sh) or SITE_TOKEN, and SITE_REPO (owner/name).
set -euo pipefail
if [ ! -f site_out/index.html ]; then echo "Nothing built, nothing to publish."; exit 0; fi
dir=$(mktemp -d)
if [ -n "${SITE_DEPLOY_KEY:-}" ]; then          # set up by tools/setup.sh: a deploy key that never expires
  key=$(mktemp); printf '%s\n' "$SITE_DEPLOY_KEY" > "$key"; chmod 600 "$key"
  export GIT_SSH_COMMAND="ssh -i $key -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
  url="git@github.com:${SITE_REPO}.git"
elif [ -n "${SITE_TOKEN:-}" ]; then            # set up by hand (README): a fine-grained token
  url="https://x-access-token:${SITE_TOKEN}@github.com/${SITE_REPO}.git"
else
  echo "::error::No way to publish: neither the SITE_DEPLOY_KEY nor the SITE_TOKEN secret is set. See SETUP.md."; exit 1
fi
url="${SITE_GIT_URL:-$url}"   # SITE_GIT_URL only for testing
if ! git clone --depth 1 "$url" "$dir" 2>/dev/null; then
  echo "::error::Could not open the site repo ${SITE_REPO}. Check that it exists and that the deploy key or token can still write to it (SETUP.md, 'When publishing fails')."; exit 1; fi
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
