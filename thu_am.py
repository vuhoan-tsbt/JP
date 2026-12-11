# -*- coding: utf-8 -*-
"""Thu tiếng Nhật cho từng bài, gộp mỗi bài thành một file MP3 kèm mốc thời gian.

edge-tts chèn khoảng lặng khá dài ở đầu và cuối mỗi lần thu, nên mỗi đoạn
được giải mã ra PCM, cắt bỏ phần im, rồi mã hoá lại. Nhờ vậy dung lượng
còn khoảng 40% so với giữ nguyên.

Mỗi bài cho ra một file MP3 duy nhất; trang web nhảy tới đúng mốc của từng
mục rồi dừng lại khi hết mục đó, giống cách làm ở phần luyện nói tiếng Anh.
"""
import argparse
import array
import asyncio
import glob
import json
import os
import sys

import edge_tts
import lameenc
import miniaudio

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(ROOT, "audio")

GIONG = "ja-JP-NanamiNeural"
TOC_DO = "-10%"
TAN_SO = 24000
BITRATE = 48                 # kbps -> 6000 byte mỗi giây
BYTE_MOI_GIAY = BITRATE * 1000 / 8
NGUONG_IM = 0.012            # so với biên độ lớn nhất của đoạn
LE_GIAY = 0.05               # chừa lại hai đầu cho khỏi cụt tiếng
CUNG_LUC = 6                 # số yêu cầu gửi song song


async def thu_tho(text):
    buf = b""
    async for c in edge_tts.Communicate(text, GIONG, rate=TOC_DO).stream():
        if c["type"] == "audio":
            buf += c["data"]
    return buf


def cat_im_lang(mp3):
    d = miniaudio.decode(mp3, output_format=miniaudio.SampleFormat.SIGNED16,
                         nchannels=1, sample_rate=TAN_SO)
    s = d.samples
    n = len(s)
    if not n:
        return array.array("h")
    dinh = max(1, max(abs(x) for x in s))
    nguong = dinh * NGUONG_IM
    a = 0
    while a < n and abs(s[a]) < nguong:
        a += 1
    b = n - 1
    while b > a and abs(s[b]) < nguong:
        b -= 1
    le = int(LE_GIAY * TAN_SO)
    a = max(0, a - le)
    b = min(n - 1, b + le)
    return array.array("h", s[a:b + 1])


def ma_hoa(pcm):
    e = lameenc.Encoder()
    e.set_bit_rate(BITRATE)
    e.set_in_sample_rate(TAN_SO)
    e.set_channels(1)
    e.set_quality(2)
    e.silence()
    return e.encode(pcm.tobytes()) + e.flush()


async def mot_doan(text, khoa_dem):
    """Thu một chuỗi rồi trả về MP3 đã cắt khoảng lặng."""
    async with khoa_dem:
        for lan in range(3):
            try:
                tho = await thu_tho(text)
                if tho:
                    return ma_hoa(cat_im_lang(tho))
            except Exception as e:
                if lan == 2:
                    print("    ! khong thu duoc %r: %s" % (text, e))
                await asyncio.sleep(1.5 * (lan + 1))
        return b""


def cac_chuoi(bai):
    """Những chuỗi cần đọc trong một bài, theo đúng thứ tự ghép file."""
    ra = []
    for m in bai["items"]:
        ra.append(("a", m.get("d") or m["t"]))
        if m.get("vd"):
            ra.append(("va", m["vd"]))
    return ra


async def lam_mot_bai(bai, khoa_dem):
    can = cac_chuoi(bai)
    phan = await asyncio.gather(*[mot_doan(t, khoa_dem) for _, t in can])

    duong = b""
    moc = []
    for (loai, _), mp3 in zip(can, phan):
        moc.append((loai, round(len(duong) / BYTE_MOI_GIAY, 3), len(mp3) / BYTE_MOI_GIAY))
        duong += mp3

    # gắn mốc ngược lại vào từng mục
    k = 0
    for m in bai["items"]:
        loai, bd, dai = moc[k]; k += 1
        m["a"] = bd
        m["al"] = round(dai, 3)
        if m.get("vd"):
            loai, bd, dai = moc[k]; k += 1
            m["va"] = bd
            m["val"] = round(dai, 3)

    os.makedirs(AUDIO, exist_ok=True)
    ten = bai["id"] + ".mp3"
    with open(os.path.join(AUDIO, ten), "wb") as f:
        f.write(duong)
    bai["mp3"] = ten
    bai["dur"] = round(len(duong) / BYTE_MOI_GIAY, 2)
    return len(duong), len(can)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tep", nargs="*", help="tên file json trong thư mục data, bỏ trống là làm hết")
    ap.add_argument("--lam-lai", action="store_true", help="thu lại cả bài đã có file mp3")
    g = ap.parse_args()

    ds = [os.path.join(ROOT, "data", t) for t in g.tep] if g.tep else \
         sorted(glob.glob(os.path.join(ROOT, "data", "*.json")))

    khoa_dem = asyncio.Semaphore(CUNG_LUC)
    tong_byte = tong_doan = 0

    for tep in ds:
        bais = json.load(open(tep, encoding="utf-8"))
        doi = False
        for bai in bais:
            co_san = os.path.exists(os.path.join(AUDIO, bai["id"] + ".mp3"))
            if co_san and not g.lam_lai and bai.get("mp3"):
                print("  bo qua %-10s (da co)" % bai["id"])
                continue
            byte, so = await lam_mot_bai(bai, khoa_dem)
            doi = True
            tong_byte += byte
            tong_doan += so
            print("  %-10s %3d doan  %6.1f KB  %5.1f giay  %s"
                  % (bai["id"], so, byte / 1024, bai["dur"], bai["title"][:30]))
            sys.stdout.flush()
        if doi:
            json.dump(bais, open(tep, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("\nTong: %d doan, %.2f MB mp3 (~%.2f MB khi nhung base64)"
          % (tong_doan, tong_byte / 1048576, tong_byte * 1.34 / 1048576))


if __name__ == "__main__":
    asyncio.run(main())
