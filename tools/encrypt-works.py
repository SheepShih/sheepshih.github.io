#!/usr/bin/env python3
"""Works の中身を暗号化して assets/works.enc.json に書き出す。

  WORKS_PASS=番号 python3 tools/encrypt-works.py
  WORKS_PASS=番号1,番号2 python3 tools/encrypt-works.py   (どの番号でも開けるようにする)

中身の原稿は private/works-content.html(gitの対象外)。
番号はこのファイルにもリポジトリにも書かないこと。
必要なライブラリ: cryptography
"""
import base64, json, os, sys
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITER = 600000

passwords = [p.strip() for p in os.environ.get("WORKS_PASS", "").split(",") if p.strip()]
if not passwords or not all(p.isdigit() for p in passwords):
    sys.exit("WORKS_PASS に数字の番号を指定してください(複数はカンマ区切り)")
if len({len(p) for p in passwords}) != 1:
    sys.exit("番号はすべて同じ桁数にしてください")
plain = open(os.path.join(ROOT, "private/works-content.html"), "rb").read()
b64 = lambda b: base64.b64encode(b).decode()
# 中身はランダムな鍵で暗号化し、その鍵を番号ごとに包んで持つ(どの番号でも開ける)
content_key, iv = AESGCM.generate_key(256), os.urandom(12)
ct = AESGCM(content_key).encrypt(iv, plain, None)
salt = os.urandom(16)
keys = []
for p in passwords:
    k = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(p.encode())
    kiv = os.urandom(12)
    keys.append({"iv": b64(kiv), "wk": b64(AESGCM(k).encrypt(kiv, content_key, None))})
random_order = sorted(keys, key=lambda _: os.urandom(4))
data = {"iter": ITER, "digits": len(passwords[0]), "salt": b64(salt), "keys": random_order, "iv": b64(iv), "ct": b64(ct)}
with open(os.path.join(ROOT, "assets/works.enc.json"), "w") as f:
    json.dump(data, f)
print("wrote assets/works.enc.json")
