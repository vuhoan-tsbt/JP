# -*- coding: utf-8 -*-
"""Mã hoá lại các file tiếng xuống bitrate thấp hơn cho nhẹ trang.

Mốc thời gian của từng mục tính bằng GIÂY nên không đổi khi đổi bitrate —
chỉ số byte mỗi giây thay đổi, mà trang web không dùng tới con số đó.
Script kiểm lại thời lượng trước và sau để chắc chắn không lệch.
"""
import argparse
import array
import glob
import json
import os

import lameenc
import miniaudio

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(ROOT, "audio")
TAN_SO = 24000


def doi_bitrate(mp3, kbps):
    d = miniaudio.decode(mp3, output_format=miniaudio.SampleFormat.SIGNED16,
                         nchannels=1, sample_rate=TAN_SO)
    pcm = array.array("h", d.samples)
    e = lameenc.Encoder()
    e.set_bit_rate(kbps)
    e.set_in_sample_rate(TAN_SO)
    e.set_channels(1)
    e.set_quality(2)
    e.silence()
    return e.encode(pcm.tobytes()) + e.flush(), len(pcm) / TAN_SO


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kbps", type=int, default=32)
    g = ap.parse_args()

    truoc = sau = 0
    lech = []
    bo_qua = 0
    for mp3 in sorted(glob.glob(os.path.join(AUDIO, "*.mp3"))):
        goc = open(mp3, "rb").read()
        # Bỏ qua file đã ở đúng bitrate: mã hoá lại lần nữa chỉ làm giảm chất tiếng.
        d = miniaudio.mp3_get_file_info(mp3)
        kbps_hien = len(goc) * 8 / 1000.0 / max(d.duration, 0.001)
        if kbps_hien <= g.kbps * 1.15:
            bo_qua += 1
            truoc += len(goc)
            sau += len(goc)
            continue
        moi, giay_moi = doi_bitrate(goc, g.kbps)
        open(mp3, "wb").write(moi)
        truoc += len(goc)
        sau += len(moi)
        print("  %-14s %7.1f KB -> %7.1f KB   %5.1f giay"
              % (os.path.basename(mp3), len(goc) / 1024, len(moi) / 1024, giay_moi))
    print("\nBo qua %d file da o dung bitrate." % bo_qua)

    # đối chiếu lại thời lượng với mốc đã ghi trong dữ liệu
    for tep in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
        for b in json.load(open(tep, encoding="utf-8")):
            p = os.path.join(AUDIO, b.get("mp3") or "")
            if not b.get("mp3") or not os.path.exists(p):
                continue
            d = miniaudio.decode(open(p, "rb").read(),
                                 output_format=miniaudio.SampleFormat.SIGNED16,
                                 nchannels=1, sample_rate=TAN_SO)
            that = len(d.samples) / TAN_SO
            if abs(that - b["dur"]) > 0.35:
                lech.append("%s: ghi %.2f giay nhung file dai %.2f giay"
                            % (b["id"], b["dur"], that))
            cuoi = max((m.get("va", m.get("a", 0)) + m.get("val", m.get("al", 0)))
                       for m in b["items"])
            if cuoi > that + 0.4:
                lech.append("%s: moc cuoi %.2f vuot thoi luong %.2f" % (b["id"], cuoi, that))

    print("\n%s -> %d kbps: %.2f MB -> %.2f MB (con %.0f%%)"
          % ("Toan bo tieng", g.kbps, truoc / 1048576, sau / 1048576, sau / truoc * 100))
    print("Khi nhung base64: %.2f MB" % (sau * 1.34 / 1048576))
    if lech:
        print("LECH THOI LUONG:")
        for l in lech:
            print("  -", l)
    else:
        print("Thoi luong va moc thoi gian khop het.")


if __name__ == "__main__":
    main()
