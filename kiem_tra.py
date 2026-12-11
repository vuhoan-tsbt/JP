# -*- coding: utf-8 -*-
"""Soi dữ liệu tiếng Nhật: ô trống, chữ lạc, kana sai, romaji sai, trùng mục."""
import glob
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))

HIRA = r"ぁ-ゟ"
KATA = r"゠-ヿ"
KANJI = r"一-鿿"
DAU = r"　-〿！-｠"          # 。、「」？！ và dấu toàn rộng
SO = r"0-9０-９"
CHO_PHEP_JA = re.compile("[^%s%s%s%s%s ]" % (HIRA, KATA, KANJI, DAU, SO))
CHI_KANA = re.compile("[^%s%s ]" % (HIRA, KATA))
CHI_KANA_ROI = re.compile("[^%s%s()・ ]" % (HIRA, KATA))
CHI_ROMAJI = re.compile(r"[^a-z' \-/~.()]")
VIET = re.compile(r"[À-ỹ]")


def ten_chu(c):
    try:
        return unicodedata.name(c)
    except ValueError:
        return "U+%04X" % ord(c)


def main():
    teps = sorted(glob.glob(os.path.join(ROOT, "data", "*.json")))
    loi, canh = [], []
    tat_ca = []

    for tep in teps:
        ten = os.path.basename(tep)
        try:
            bais = json.load(open(tep, encoding="utf-8"))
        except Exception as e:
            loi.append("%s: JSON hỏng — %s" % (ten, e))
            continue
        for b in bais:
            tat_ca.append((ten, b))
            for k in ("id", "cap", "phan", "title", "items"):
                if k not in b:
                    loi.append("%s/%s: thiếu khoá %s" % (ten, b.get("id", "?"), k))
            if b.get("cap") not in ("N5", "N4", "N3"):
                loi.append("%s: cấp lạ %r" % (b.get("id"), b.get("cap")))

            thay = {}
            for i, m in enumerate(b.get("items", [])):
                vt = "%s mục %d (%s)" % (b.get("id"), i + 1, m.get("t", "?"))

                for k in ("t", "d", "r", "v", "p"):
                    if not str(m.get(k, "")).strip():
                        loi.append("%s: ô %s trống" % (vt, k))

                # chữ lạc trong phần tiếng Nhật
                for k in ("t", "d", "vd"):
                    s = m.get(k, "")
                    if not s:
                        continue
                    la = CHO_PHEP_JA.findall(s)
                    if la:
                        loi.append("%s: ô %s lẫn chữ lạ %s trong %r"
                                   % (vt, k, [ten_chu(c) for c in sorted(set(la))][:3], s))

                # âm On viết katakana, âm Kun viết hiragana
                for k in ("on", "kun"):
                    if m.get(k) and CHI_KANA_ROI.findall(m[k]):
                        loi.append("%s: ô %s %r có ký tự lạ" % (vt, k, m[k]))

                # cách đọc phải thuần kana
                # ngữ pháp thì ô d chứa cả câu ví dụ nên không soi kana
                d = m.get("d", "")
                if b.get("phan") not in ("nguphap", "kiemtra") and d and CHI_KANA.findall(d):
                    loi.append("%s: cách đọc %r không thuần kana" % (vt, d))

                # romaji chỉ chữ La-tinh thường
                r = m.get("r", "")
                if r and CHI_ROMAJI.findall(r):
                    loi.append("%s: romaji %r có ký tự lạ" % (vt, r))
                if r != r.lower():
                    loi.append("%s: romaji %r phải viết thường" % (vt, r))

                # nghĩa tiếng Việt không được lẫn chữ Nhật
                v = m.get("v", "")
                if re.search("[%s%s%s]" % (HIRA, KATA, KANJI), v):
                    canh.append("%s: nghĩa %r có lẫn chữ Nhật" % (vt, v))

                # câu ví dụ nên kết thúc bằng 。
                vd = m.get("vd", "")
                if (vd and b.get("phan") not in ("kana", "kanji", "kiemtra")
                        and not vd.rstrip().endswith(("。", "？", "！"))):
                    canh.append("%s: câu ví dụ không có dấu kết %r" % (vt, vd))
                if vd and not m.get("vdv", "").strip():
                    loi.append("%s: có câu ví dụ nhưng thiếu bản dịch" % vt)
                if m.get("vdv") and not VIET.search(m["vdv"]) and len(m["vdv"]) > 12:
                    canh.append("%s: bản dịch %r trông không giống tiếng Việt" % (vt, m["vdv"]))

                if b.get("phan") == "nguphap":
                    if "____" not in m.get("cauhoi", ""):
                        loi.append("%s: thiếu câu hỏi có chỗ trống ____" % vt)
                    if not m.get("giai", "").strip():
                        loi.append("%s: thiếu lời giải thích" % vt)

                if m.get("t") in thay:
                    loi.append("%s: trùng với mục %d trong cùng bài" % (vt, thay[m["t"]]))
                thay[m["t"]] = i + 1

                # mốc tiếng
                if "a" in m and ("al" not in m or m["a"] < 0):
                    loi.append("%s: mốc tiếng hỏng" % vt)
                if "a" in m and b.get("dur") and m["a"] + m.get("al", 0) > b["dur"] + 0.4:
                    loi.append("%s: mốc tiếng vượt thời lượng bài" % vt)

    # trùng mục giữa các bài
    gap = {}
    for ten, b in tat_ca:
        for m in b.get("items", []):
            k = (m.get("t"), m.get("v"))
            gap.setdefault(k, []).append(b.get("id"))
    trung = {k: v for k, v in gap.items() if len(v) > 1}

    # ───── in kết quả ─────
    theo = {}
    for ten, b in tat_ca:
        theo.setdefault((b.get("cap"), b.get("phan")), []).append(b)
    for (cap, phan), ds in sorted(theo.items()):
        co_tieng = sum(1 for x in ds if x.get("mp3"))
        print("%-3s %-6s %2d bài · %4d mục · %d bài đã có tiếng"
              % (cap, phan, len(ds), sum(len(x["items"]) for x in ds), co_tieng))
        for b in ds:
            print("     %-12s %-40s %3d mục%s"
                  % (b["id"], b["title"][:40], len(b["items"]),
                     "" if b.get("mp3") else "   (chưa thu tiếng)"))
    print("\nTổng: %d bài, %d mục"
          % (len(tat_ca), sum(len(b["items"]) for _, b in tat_ca)))
    if trung:
        print("Mục xuất hiện ở nhiều bài (%d):" % len(trung))
        for (t, v), ds in list(trung.items())[:10]:
            print("   %-10s %-24s %s" % (t, v, ds))

    if canh:
        print("\nCẢNH BÁO (%d):" % len(canh))
        for c in canh[:20]:
            print("  ?", c)
    print("\n" + ("LỖI (%d):" % len(loi) if loi else "Không có lỗi."))
    for l in loi:
        print("  -", l)
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
