# -*- coding: utf-8 -*-
"""Gộp dữ liệu và tiếng thu sẵn thành một file index.html chạy độc lập."""
import glob
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

bais = []
for tep in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
    bais += json.load(open(tep, encoding="utf-8"))

tong_mp3 = 0
thieu = []
for b in bais:
    mp3 = os.path.join(ROOT, "audio", b.get("mp3") or "")
    if b.get("mp3") and os.path.exists(mp3):
        tong_mp3 += os.path.getsize(mp3)
    else:
        thieu.append(b["id"])
        b.pop("mp3", None)

tpl = open(os.path.join(ROOT, "template.html"), encoding="utf-8").read()
assert tpl.count("/*__DATA__*/") == 1, "thieu moc dat du lieu"
html = tpl.replace("/*__DATA__*/", json.dumps(bais, ensure_ascii=False, separators=(",", ":")))

out = os.path.join(ROOT, "index.html")
open(out, "w", encoding="utf-8").write(html)

theo_cap = {}
for b in bais:
    theo_cap.setdefault((b["cap"], b["phan"]), []).append(b)
for (cap, phan), ds in sorted(theo_cap.items()):
    print("%-3s %-8s %2d bai, %4d muc, %5.1f giay tieng"
          % (cap, phan, len(ds), sum(len(x["items"]) for x in ds),
             sum(x.get("dur", 0) for x in ds)))
print()
print("tong   : %d bai, %d muc" % (len(bais), sum(len(b["items"]) for b in bais)))
print("index.html : %.2f MB (chi chu)" % (os.path.getsize(out) / 1048576))
print("audio/     : %.2f MB trong %d file ben canh"
      % (tong_mp3 / 1048576, len([b for b in bais if b.get("mp3")])))
if thieu:
    print("CHUA CO TIENG:", ", ".join(thieu))
print("saved  :", out)
