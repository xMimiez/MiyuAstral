"""Sign the repository like `astral-dev sign --key`, or check a signed copy. Run after every change.

python sign.py path/to/key-folder            makes the key on first use, then signs
python sign.py --check PUBLIC_KEY [URL]      checks this folder, or the published one
"""
import base64
import hashlib
import sys
import tomllib
import urllib.request
from pathlib import Path
from urllib.parse import quote

from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

ROOT = Path(__file__).parent.parent
sha = lambda data: hashlib.sha256(data).hexdigest()
message = lambda files: ("astral-plugin-v2\n" + "".join(f"{p} {s}\n" for p, s in sorted(files.items()))).encode()


def sign(folder):
    private = folder / "repo-signing.pem"
    if not private.exists():
        folder.mkdir(parents=True, exist_ok=True)
        new = Ed25519PrivateKey.generate()
        private.write_bytes(new.private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()))
        public = base64.b64encode(new.public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)).decode()
        (folder / "repo-signing.pub").write_text(public + "\n", newline="\n")
    key = ser.load_pem_private_key(private.read_bytes(), None)
    seal = lambda data: base64.b64encode(key.sign(data)).decode()
    for manifest in (ROOT / "bundles").glob("*/manifest.toml"):
        at = manifest.parent
        files = {p.relative_to(at).as_posix(): sha(p.read_bytes()) for p in at.rglob("*") if p.is_file() and p != at / "signature"}
        rows = "".join(f'"{p}" = "{s}"\n' for p, s in sorted(files.items()))
        (at / "signature").write_text(f'signature = "{seal(message(files))}"\n\n[files]\n{rows}', newline="\n")
        print("signed", at.name, len(files), "files")
    (ROOT / "index.toml.sig").write_text(seal((ROOT / "index.toml").read_bytes()), newline="\n")
    public = (folder / "repo-signing.pub").read_text().strip()
    url = "https://raw.githubusercontent.com/xMimiez/MiyuAstral/HEAD/index.toml"
    print("public key", public)
    print(f"astral://repo/add?url={quote(url, safe='')}&key={quote(public, safe='')}&name=Miyu")


def check(public, base=None):
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public))
    get = (lambda p: urllib.request.urlopen(base + quote(p)).read()) if base else (lambda p: (ROOT / p).read_bytes())
    index = get("index.toml")
    key.verify(base64.b64decode(get("index.toml.sig")), index)
    for entry in tomllib.loads(index.decode())["bundles"]:
        document = tomllib.loads(get(entry["base"] + "signature").decode())
        key.verify(base64.b64decode(document["signature"]), message(document["files"]))
        for path, digest in document["files"].items():
            data = get(entry["base"] + path)
            assert sha(data) == digest and len(data) <= 1 << 20, path
        print(entry["id"], len(document["files"]), "files match their signature")


if sys.argv[1] == "--check":
    check(*sys.argv[2:4])
else:
    sign(Path(sys.argv[1]))