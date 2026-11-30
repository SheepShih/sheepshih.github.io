"""Works のケーススタディで見せる動画を暗号化して assets/media/<名前>.bin に書き出す。

  python3 tools/encrypt-media.py case01 /path/to/case01.mp4

動画ごとの鍵は private/media-keys.json(gitの対象外)に保存し、毎回同じ鍵を使う。
鍵は private/works-content.html の data-key に書く。その原稿は番号で暗号化されるので、
番号を知らない人は動画ファイルを取れても再生できない。
必要なライブラリ: cryptography
"""
import base64, json, os, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = os.path.join(ROOT, "private/media-keys.json")

if len(sys.argv) != 3:
    sys.exit("使い方: encrypt-media.py <名前> <動画ファイル>")
name, src = sys.argv[1], sys.argv[2]
keys = json.load(open(KEYS)) if os.path.exists(KEYS) else {}
if name not in keys:
    keys[name] = base64.b64encode(AESGCM.generate_key(bit_length=256)).decode()
    with open(KEYS, "w") as f:
        json.dump(keys, f, indent=2)
key = base64.b64decode(keys[name])
iv = os.urandom(12)
ct = AESGCM(key).encrypt(iv, open(src, "rb").read(), None)
os.makedirs(os.path.join(ROOT, "assets/media"), exist_ok=True)
out = os.path.join(ROOT, "assets/media", name + ".bin")
with open(out, "wb") as f:
    f.write(iv + ct)  # 先頭 12 バイトが iv、残りが暗号文(認証タグ込み)
print("wrote", os.path.relpath(out, ROOT), "key:", keys[name])
