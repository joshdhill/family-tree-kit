#!/bin/bash
# Copy the built site (site_out/) into the public site repo and push it. The GitHub Action runs this.
# Uses SITE_DEPLOY_KEY, or the key in .publish/key.enc (tools/publish_key.py), or SITE_TOKEN; and SITE_REPO.
set -euo pipefail
if [ ! -f site_out/index.html ]; then echo "Nothing built, nothing to publish."; exit 0; fi
dir=$(mktemp -d)
usekey(){ key=$(mktemp); printf '%s\n' "$1" > "$key"; chmod 600 "$key"
  export GIT_SSH_COMMAND="ssh -i $key -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
  url="git@github.com:${SITE_REPO}.git"; }
if [ -n "${SITE_DEPLOY_KEY:-}" ]; then usekey "$SITE_DEPLOY_KEY"          # made by tools/setup.sh
elif [ -f .publish/key.enc ] && pk=$(python3 tools/publish_key.py private 2>/dev/null); then usekey "$pk"   # made by the action itself
elif [ -n "${SITE_TOKEN:-}" ]; then url="https://x-access-token:${SITE_TOKEN}@github.com/${SITE_REPO}.git"   # a token, set by hand
else
  echo "::error::No way to publish yet: set the SITE_PASSWORD secret and run this action once to make PUBLISH-KEY.txt (SETUP.md)."; exit 1
fi
url="${SITE_GIT_URL:-$url}"   # SITE_GIT_URL only for testing
if ! git clone --depth 1 "$url" "$dir" 2>/dev/null; then
  echo "::error::Could not write to the site repo ${SITE_REPO}. If this is the first publish: add the line in PUBLISH-KEY.txt to ${SITE_REPO} as a deploy key with write access, then run this action again (SETUP.md). Otherwise see SETUP.md, 'When publishing fails'."; exit 1; fi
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
