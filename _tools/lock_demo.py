# /demo/ の16ページに合いことばの鍵をかける。使い方：python3 _tools/lock_demo.py <合いことばのファイル> <元のdemoフォルダ>
# 中身は AES-256-GCM（鍵は PBKDF2-SHA256 60万回）。合いことばはこのリポジトリに置かない
import sys, os, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pw = open(sys.argv[1], encoding="utf-8").read().strip().lower().replace("-", "")
src = sys.argv[2]; N = 600000; salt = os.urandom(16)
key = PBKDF2HMAC(hashes.SHA256(), 32, salt, N).derive(pw.encode())
b = lambda x: base64.b64encode(x).decode()
TPL = open(os.path.join(os.path.dirname(__file__), "lock_page.html"), encoding="utf-8").read()
n = 0
for d, _, fs in os.walk(src):
    for f in fs:
        if not f.endswith(".html"): continue
        p = os.path.join(d, f); rel = os.path.relpath(p, src); raw = open(p, "rb").read(); iv = os.urandom(12)
        assert b"lock_demo" not in raw, "もう鍵がかかっています: " + rel
        out = TPL.replace("@@UP@@", "../" * (rel.count(os.sep) + 1)).replace("@@S@@", b(salt)).replace("@@I@@", b(iv)).replace("@@N@@", str(N)).replace("@@C@@", b(AESGCM(key).encrypt(iv, raw, None)))
        q = os.path.join(ROOT, "demo", rel); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, "w", encoding="utf-8").write(out); n += 1
print("鍵をかけた", n)
