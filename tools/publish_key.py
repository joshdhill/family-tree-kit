#!/usr/bin/env python3
"""The key that lets this repo publish to the site repo, made without anyone copying a secret.

    python3 tools/publish_key.py make      # the publish action runs this; makes the key once
    python3 tools/publish_key.py private   # prints the private key (publish.sh uses it)

The first time the publish action runs with SITE_PASSWORD set, it makes an SSH key pair:
- PUBLISH-KEY.txt (repo root) holds the PUBLIC half, one line. Add it to the site repo as a deploy key with
  write access (SETUP.md). A public key is safe to show; it only lets the matching private key in.
- .publish/key.enc holds the PRIVATE half, encrypted with the site password, so it's useless without it.
It never expires. If the site password changes, the next run makes a new pair by itself; the new line in
PUBLISH-KEY.txt then replaces the old deploy key on the site repo.
"""
import base64, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "PUBLISH-KEY.txt")
ENC = os.path.join(ROOT, ".publish", "key.enc")
ITER = 210000


def kdf(pw, salt):
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw.encode())


def make(pw):
    if os.path.exists(ENC) and os.path.exists(PUB):
        try:
            decrypt(pw); print("publish key: already made (PUBLISH-KEY.txt)"); return
        except Exception:   # the site password was changed: the old key can't be opened, so make a new one
            print("::warning::The site password changed, so a new publish key was made. Replace the deploy key on "
                  "the site repo with the new line in PUBLISH-KEY.txt (SETUP.md, 'Changing the password').")
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization as s
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    k = Ed25519PrivateKey.generate()
    priv = k.private_bytes(s.Encoding.PEM, s.PrivateFormat.OpenSSH, s.NoEncryption())
    pub = k.public_key().public_bytes(s.Encoding.OpenSSH, s.PublicFormat.OpenSSH).decode() + " family-tree-publisher"
    salt, iv = os.urandom(16), os.urandom(12)
    blob = salt + iv + AESGCM(kdf(pw, salt)).encrypt(iv, priv, None)
    os.makedirs(os.path.dirname(ENC), exist_ok=True)
    open(ENC, "w").write(base64.b64encode(blob).decode() + "\n")
    open(PUB, "w").write(pub + "\n")
    print("publish key: made. Add the line in PUBLISH-KEY.txt to the site repo as a deploy key with write access (SETUP.md).")


def decrypt(pw):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    blob = base64.b64decode(open(ENC).read())
    return AESGCM(kdf(pw, blob[:16])).decrypt(blob[16:28], blob[28:], None).decode()


def private(pw):
    sys.stdout.write(decrypt(pw))


WEAK = {"change-me", "changeme", "password", "password1", "1234", "12345", "123456", "secret", "family", "test", "preview"}

if __name__ == "__main__":
    pw = os.environ.get("SITE_PASSWORD", "").strip().lower()
    if not pw: sys.exit("publish key: SITE_PASSWORD is not set")
    if sys.argv[1] == "make" and (pw in WEAK or len(pw) < 6):
        print("::warning::The site password is a placeholder or too easy to guess. Ask the owner for a real one and "
              "update the SITE_PASSWORD secret before sharing the site (SETUP.md, 'Changing the password').")
    {"make": make, "private": private}[sys.argv[1]](pw)
