#!/bin/bash
# One-command setup for an agent with a terminal and the GitHub CLI (gh) signed in to the owner's account.
#
#   bash tools/setup.sh --password "what the family types"            # run inside the owner's new tree repo
#   bash tools/setup.sh --password "..." --site family-site --dry-run  # show what it would do
#
# It makes the public site repo, turns on GitHub Pages, connects the two with a deploy key (no token to renew),
# stores the password as a secret, and starts the first publish. Safe to run again: it skips what's done.
# How to get here from nothing: SETUP.md, path A.
set -euo pipefail
PW=""; SITE="family-site"; DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --password) PW="$2"; shift 2;;
    --site) SITE="$2"; shift 2;;
    --dry-run) DRY=1; shift;;
    *) echo "unknown option $1"; exit 2;;
  esac
done
run(){ if [ $DRY = 1 ]; then echo "[dry run] $*"; else "$@"; fi; }
say(){ echo "setup: $*"; }

command -v gh >/dev/null || { say "the GitHub CLI (gh) is not installed: https://cli.github.com, then 'gh auth login'"; exit 1; }
gh auth status >/dev/null 2>&1 || { say "gh is not signed in. Run 'gh auth login' (the owner approves it in their browser)."; exit 1; }
[ -n "$PW" ] || { say "give the site password: --password \"...\" (ask the owner what the family should type)"; exit 1; }
OWNER=$(gh api user --jq .login)
TREE=$(gh repo view --json nameWithOwner --jq .nameWithOwner 2>/dev/null) || { say "run this inside the tree repo (made from the template; SETUP.md, path A, step 2)"; exit 1; }
say "tree repo $TREE, site repo $OWNER/$SITE"

# 1. the public site repo, with a README so Pages has a branch to serve
if gh repo view "$OWNER/$SITE" >/dev/null 2>&1; then say "site repo exists"
else run gh repo create "$OWNER/$SITE" --public --add-readme --description "Family tree site (encrypted)"; fi

# 2. GitHub Pages from main, root
if gh api "repos/$OWNER/$SITE/pages" >/dev/null 2>&1; then say "Pages already on"
else
  for i in 1 2 3 4 5; do   # a brand-new repo can take a few seconds before Pages accepts it
    if run gh api -X POST "repos/$OWNER/$SITE/pages" -f "source[branch]=main" -f "source[path]=/" >/dev/null 2>&1; then break; fi
    say "waiting for the new repo..."; [ $DRY = 1 ] || sleep 5
  done
fi

# 3. a deploy key: the private half goes to the tree repo as a secret, the public half to the site repo
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
if command -v ssh-keygen >/dev/null; then
  ssh-keygen -q -t ed25519 -N "" -C "family tree publisher" -f "$tmp/key"
else
  python3 - "$tmp/key" <<'PY'
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization as s
k = Ed25519PrivateKey.generate()
open(sys.argv[1], "wb").write(k.private_bytes(s.Encoding.PEM, s.PrivateFormat.OpenSSH, s.NoEncryption()))
open(sys.argv[1] + ".pub", "wb").write(k.public_key().public_bytes(s.Encoding.OpenSSH, s.PublicFormat.OpenSSH) + b" family tree publisher\n")
PY
fi
run gh repo deploy-key add "$tmp/key.pub" -R "$OWNER/$SITE" --allow-write --title "family tree publisher $(date +%Y-%m-%d)"
if [ $DRY = 1 ]; then echo "[dry run] gh secret set SITE_DEPLOY_KEY -R $TREE < private key"
else gh secret set SITE_DEPLOY_KEY -R "$TREE" < "$tmp/key"; fi

# 4. the password and the site repo's name
if [ $DRY = 1 ]; then echo "[dry run] gh secret set SITE_PASSWORD -R $TREE"
else printf '%s' "$PW" | gh secret set SITE_PASSWORD -R "$TREE"; fi
run gh variable set SITE_REPO -R "$TREE" --body "$OWNER/$SITE"

# 5. first publish
run gh workflow enable publish.yml -R "$TREE" >/dev/null 2>&1 || true
run gh workflow run publish.yml -R "$TREE"
lower=$(echo "$OWNER" | tr '[:upper:]' '[:lower:]')
say "done. The site will be at https://$lower.github.io/$SITE/ once the tree has people in it."
say "watch the publish: gh run watch -R $TREE  (or the repo's Actions tab)"
