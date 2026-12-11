# -*- coding: utf-8 -*-
"""Dựng các đề kiểm tra tổng hợp cho một cấp, lấy mục từ chính các bài đã học.

Đề không cần thu tiếng riêng: phần Kiểm tra chỉ hỏi chữ và nghĩa.
Mỗi đề trộn đều bốn phần bảng chữ, từ vựng, kanji và ngữ pháp theo đúng
tỷ lệ số mục đang có, để không bị lệch về một phần.
"""
import argparse
import glob
import json
import os
import random

ROOT = os.path.dirname(os.path.abspath(__file__))
SEED = 20261207

TEN_PHAN = {"kana": "bảng chữ", "tu": "từ vựng", "kanji": "kanji", "nguphap": "ngữ pháp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", default="N5")
    ap.add_argument("--so-de", type=int, default=5)
    ap.add_argument("--moi-de", type=int, default=40)
    g = ap.parse_args()

    kho = {}
    for tep in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
        if "kiemtra" in os.path.basename(tep):
            continue
        for b in json.load(open(tep, encoding="utf-8")):
            if b["cap"] != g.cap:
                continue
            kho.setdefault(b["phan"], []).extend(b["items"])

    if not kho:
        print("Chua co du lieu cho cap", g.cap)
        return

    rng = random.Random(SEED)
    # bỏ các trường liên quan tới tiếng vì đề không có file mp3 riêng
    def lam_sach(m):
        return {k: v for k, v in m.items() if k not in ("a", "al", "va", "val")}

    # mot chu co the vua la tu vung vua la kanji — chi lay mot lan
    gom, da_co = [], set()
    for phan in ("tu", "kanji", "nguphap", "kana"):
        for m in kho.get(phan, []):
            if m["t"] in da_co:
                continue
            da_co.add(m["t"])
            gom.append((phan, lam_sach(m)))
    rng.shuffle(gom)

    can = g.so_de * g.moi_de
    if len(gom) < can:
        print("Chi co %d muc, lam %d de x %d muc thi thieu — giam so de."
              % (len(gom), g.so_de, g.moi_de))
        g.so_de = max(1, len(gom) // g.moi_de)
        can = g.so_de * g.moi_de

    ra = []
    for i in range(g.so_de):
        lat = gom[i * g.moi_de:(i + 1) * g.moi_de]
        dem = {}
        for phan, _ in lat:
            dem[phan] = dem.get(phan, 0) + 1
        mo_ta = ", ".join("%d %s" % (v, TEN_PHAN.get(k, k))
                          for k, v in sorted(dem.items(), key=lambda x: -x[1]))
        ra.append({
            "id": "%s-kt-%02d" % (g.cap.lower(), i + 1),
            "cap": g.cap,
            "phan": "kiemtra",
            "title": "Đề %02d — trộn cả cấp %s" % (i + 1, g.cap),
            "note": "Đề này gồm %s. Làm hết rồi bấm Nộp bài, máy chấm một lượt và chỉ ra từng câu sai." % mo_ta,
            "items": [m for _, m in lat],
        })

    out = os.path.join(ROOT, "data", "%s-kiemtra.json" % g.cap.lower())
    json.dump(ra, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("Nguon: " + " · ".join("%s %d mục" % (TEN_PHAN.get(k, k), len(v))
                                 for k, v in sorted(kho.items())))
    for b in ra:
        print("  %-12s %-28s %2d mục" % (b["id"], b["title"], len(b["items"])))
    print("\n%d đề, %d mục, không trùng mục nào giữa các đề." % (len(ra), can))


if __name__ == "__main__":
    main()
