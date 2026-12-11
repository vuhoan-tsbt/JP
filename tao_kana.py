# -*- coding: utf-8 -*-
"""Dựng dữ liệu bảng chữ Hiragana và Katakana, chia thành 10 bài.

Mỗi mục có dạng thống nhất với từ vựng để dùng chung sáu cách học:
  t   chữ hiện ra
  d   cách đọc bằng kana
  r   romaji
  v   nghĩa / cách đọc theo tiếng Việt
  p   loại
  vd  từ ví dụ
  vdv nghĩa từ ví dụ
"""
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

# ───────── Hiragana: chữ, romaji, gợi ý đọc, từ ví dụ, nghĩa ví dụ ─────────
H_GOC = [
    ("あ", "a",  "a",            "あめ", "mưa"),
    ("い", "i",  "i",            "いぬ", "con chó"),
    ("う", "u",  "u",            "うみ", "biển"),
    ("え", "e",  "ê",            "えき", "nhà ga"),
    ("お", "o",  "ô",            "おかね", "tiền"),
    ("か", "ka", "ca",           "かさ", "cái ô"),
    ("き", "ki", "ki",           "きって", "con tem"),
    ("く", "ku", "cu",           "くち", "cái miệng"),
    ("け", "ke", "kê",           "けしゴム", "cục tẩy"),
    ("こ", "ko", "cô",           "こども", "trẻ con"),
    ("さ", "sa", "sa",           "さかな", "con cá"),
    ("し", "shi", "si",          "しごと", "công việc"),
    ("す", "su", "su",           "すし", "sushi"),
    ("せ", "se", "sê",           "せんせい", "giáo viên"),
    ("そ", "so", "sô",           "そら", "bầu trời"),
    ("た", "ta", "ta",           "たまご", "quả trứng"),
    ("ち", "chi", "chi",         "ちかてつ", "tàu điện ngầm"),
    ("つ", "tsu", "tsu",         "つくえ", "cái bàn"),
    ("て", "te", "tê",           "てがみ", "lá thư"),
    ("と", "to", "tô",           "とけい", "đồng hồ"),
    ("な", "na", "na",           "なまえ", "tên"),
    ("に", "ni", "ni",           "にほん", "Nhật Bản"),
    ("ぬ", "nu", "nu",           "ぬの", "vải"),
    ("ね", "ne", "nê",           "ねこ", "con mèo"),
    ("の", "no", "nô",           "のみもの", "đồ uống"),
    ("は", "ha", "ha",           "はな", "bông hoa"),
    ("ひ", "hi", "hi",           "ひと", "người"),
    ("ふ", "fu", "phu",          "ふゆ", "mùa đông"),
    ("へ", "he", "hê",           "へや", "căn phòng"),
    ("ほ", "ho", "hô",           "ほん", "quyển sách"),
    ("ま", "ma", "ma",           "まど", "cửa sổ"),
    ("み", "mi", "mi",           "みず", "nước"),
    ("む", "mu", "mu",           "むし", "con sâu bọ"),
    ("め", "me", "mê",           "め", "con mắt"),
    ("も", "mo", "mô",           "もり", "khu rừng"),
    ("や", "ya", "ya",           "やま", "ngọn núi"),
    ("ゆ", "yu", "yu",           "ゆき", "tuyết"),
    ("よ", "yo", "yô",           "よる", "buổi tối"),
    ("ら", "ra", "ra",           "らいげつ", "tháng sau"),
    ("り", "ri", "ri",           "りんご", "quả táo"),
    ("る", "ru", "ru",           "るす", "vắng nhà"),
    ("れ", "re", "rê",           "れきし", "lịch sử"),
    ("ろ", "ro", "rô",           "ろく", "số sáu"),
    ("わ", "wa", "oa",           "わたし", "tôi"),
    ("を", "wo", "ô (trợ từ)",   "ほんをよむ", "đọc sách"),
    ("ん", "n",  "n cuối (ưng)", "にほん", "Nhật Bản"),
]

H_DUC = [
    ("が", "ga", "ga", "がっこう", "trường học"),
    ("ぎ", "gi", "ghi", "ぎんこう", "ngân hàng"),
    ("ぐ", "gu", "gu", "ぐあい", "tình trạng sức khoẻ"),
    ("げ", "ge", "ghê", "げんき", "khoẻ mạnh"),
    ("ご", "go", "gô", "ごはん", "cơm"),
    ("ざ", "za", "za", "ざっし", "tạp chí"),
    ("じ", "ji", "ji", "じかん", "thời gian"),
    ("ず", "zu", "zu", "みず", "nước"),
    ("ぜ", "ze", "zê", "ぜんぶ", "toàn bộ"),
    ("ぞ", "zo", "zô", "どうぞ", "xin mời"),
    ("だ", "da", "đa", "だいがく", "trường đại học"),
    ("ぢ", "ji", "ji (hiếm dùng)", "はなぢ", "chảy máu cam"),
    ("づ", "zu", "zu (hiếm dùng)", "つづく", "tiếp tục"),
    ("で", "de", "đê", "でんしゃ", "tàu điện"),
    ("ど", "do", "đô", "どあ", "cửa ra vào"),
    ("ば", "ba", "ba", "ばん", "buổi tối"),
    ("び", "bi", "bi", "びょういん", "bệnh viện"),
    ("ぶ", "bu", "bu", "ぶんか", "văn hoá"),
    ("べ", "be", "bê", "べんきょう", "việc học"),
    ("ぼ", "bo", "bô", "ぼうし", "cái mũ"),
    ("ぱ", "pa", "pa", "ぱん", "bánh mì"),
    ("ぴ", "pi", "pi", "えんぴつ", "bút chì"),
    ("ぷ", "pu", "pu", "てんぷら", "món tempura"),
    ("ぺ", "pe", "pê", "ぺん", "cây bút"),
    ("ぽ", "po", "pô", "さんぽ", "đi dạo"),
]

H_GHEP = [
    ("きゃ", "kya", "kya", "きゃく", "khách"),
    ("きゅ", "kyu", "kyu", "きゅうり", "quả dưa chuột"),
    ("きょ", "kyo", "kyô", "きょう", "hôm nay"),
    ("しゃ", "sha", "sha", "かいしゃ", "công ty"),
    ("しゅ", "shu", "shu", "しゅみ", "sở thích"),
    ("しょ", "sho", "shô", "しょくどう", "nhà ăn"),
    ("ちゃ", "cha", "cha", "おちゃ", "trà"),
    ("ちゅ", "chu", "chu", "ちゅうごく", "Trung Quốc"),
    ("ちょ", "cho", "chô", "ちょっと", "một chút"),
    ("にゃ", "nya", "nya", "こんにゃく", "thạch konnyaku"),
    ("にゅ", "nyu", "nyu", "にゅういん", "nhập viện"),
    ("にょ", "nyo", "nyô", "にょうぼう", "vợ"),
    ("ひゃ", "hya", "hya", "ひゃく", "một trăm"),
    ("ひゅ", "hyu", "hyu", "ひゅうが", "Hyuga (địa danh)"),
    ("ひょ", "hyo", "hyô", "ひょう", "bảng biểu"),
    ("みゃ", "mya", "mya", "みゃく", "mạch đập"),
    ("みゅ", "myu", "myu", "みゅーじっく", "âm nhạc"),
    ("みょ", "myo", "myô", "みょうじ", "họ"),
    ("りゃ", "rya", "rya", "りゃくす", "lược bớt"),
    ("りゅ", "ryu", "ryu", "りゅうがく", "du học"),
    ("りょ", "ryo", "ryô", "りょこう", "du lịch"),
    ("ぎゃ", "gya", "gya", "ぎゃく", "ngược lại"),
    ("ぎゅ", "gyu", "gyu", "ぎゅうにゅう", "sữa bò"),
    ("ぎょ", "gyo", "gyô", "きんぎょ", "cá vàng"),
    ("じゃ", "ja", "ja", "じゃがいも", "khoai tây"),
    ("じゅ", "ju", "ju", "じゅぎょう", "tiết học"),
    ("じょ", "jo", "jô", "じょうず", "giỏi"),
    ("びゃ", "bya", "bya", "さんびゃく", "ba trăm"),
    ("びゅ", "byu", "byu", "びゅうびゅう", "tiếng gió rít"),
    ("びょ", "byo", "byô", "びょうき", "bệnh"),
    ("ぴゃ", "pya", "pya", "ろっぴゃく", "sáu trăm"),
    ("ぴゅ", "pyu", "pyu", "ぴゅうぴゅう", "tiếng gió thổi"),
    ("ぴょ", "pyo", "pyô", "はっぴょう", "phát biểu"),
]

# ───────── Katakana: chữ và từ ví dụ là từ mượn ─────────
K_GOC = [
    ("ア", "a", "a", "アイス", "kem"),
    ("イ", "i", "i", "イタリア", "nước Ý"),
    ("ウ", "u", "u", "ウール", "len"),
    ("エ", "e", "ê", "エレベーター", "thang máy"),
    ("オ", "o", "ô", "オレンジ", "quả cam"),
    ("カ", "ka", "ca", "カメラ", "máy ảnh"),
    ("キ", "ki", "ki", "キロ", "ki-lô"),
    ("ク", "ku", "cu", "クラス", "lớp học"),
    ("ケ", "ke", "kê", "ケーキ", "bánh ngọt"),
    ("コ", "ko", "cô", "コーヒー", "cà phê"),
    ("サ", "sa", "sa", "サラダ", "món sa-lát"),
    ("シ", "shi", "si", "シャツ", "áo sơ mi"),
    ("ス", "su", "su", "スープ", "món súp"),
    ("セ", "se", "sê", "セーター", "áo len"),
    ("ソ", "so", "sô", "ソファ", "ghế sofa"),
    ("タ", "ta", "ta", "タクシー", "xe taxi"),
    ("チ", "chi", "chi", "チーズ", "phô mai"),
    ("ツ", "tsu", "tsu", "ツアー", "chuyến tour"),
    ("テ", "te", "tê", "テレビ", "ti vi"),
    ("ト", "to", "tô", "トイレ", "nhà vệ sinh"),
    ("ナ", "na", "na", "ナイフ", "con dao"),
    ("ニ", "ni", "ni", "ニュース", "bản tin"),
    ("ヌ", "nu", "nu", "ヌードル", "mì sợi"),
    ("ネ", "ne", "nê", "ネクタイ", "cà vạt"),
    ("ノ", "no", "nô", "ノート", "quyển vở"),
    ("ハ", "ha", "ha", "ハンカチ", "khăn tay"),
    ("ヒ", "hi", "hi", "ヒーター", "lò sưởi"),
    ("フ", "fu", "phu", "フォーク", "cái dĩa"),
    ("ヘ", "he", "hê", "ヘリコプター", "trực thăng"),
    ("ホ", "ho", "hô", "ホテル", "khách sạn"),
    ("マ", "ma", "ma", "マッチ", "que diêm"),
    ("ミ", "mi", "mi", "ミルク", "sữa"),
    ("ム", "mu", "mu", "ゲーム", "trò chơi"),
    ("メ", "me", "mê", "メニュー", "thực đơn"),
    ("モ", "mo", "mô", "モーター", "động cơ"),
    ("ヤ", "ya", "ya", "タイヤ", "lốp xe"),
    ("ユ", "yu", "yu", "ユーモア", "sự hài hước"),
    ("ヨ", "yo", "yô", "ヨーロッパ", "châu Âu"),
    ("ラ", "ra", "ra", "ラジオ", "radio"),
    ("リ", "ri", "ri", "リモコン", "điều khiển từ xa"),
    ("ル", "ru", "ru", "ルール", "quy tắc"),
    ("レ", "re", "rê", "レストラン", "nhà hàng"),
    ("ロ", "ro", "rô", "ロビー", "sảnh"),
    ("ワ", "wa", "oa", "ワイン", "rượu vang"),
    ("ヲ", "wo", "ô (rất hiếm)", "ヲ", "chỉ dùng trong văn cũ"),
    ("ン", "n", "n cuối (ưng)", "パン", "bánh mì"),
]

K_DUC = [
    ("ガ", "ga", "ga", "ガラス", "thuỷ tinh"),
    ("ギ", "gi", "ghi", "ギター", "đàn ghi-ta"),
    ("グ", "gu", "gu", "グラス", "cái ly"),
    ("ゲ", "ge", "ghê", "ゲーム", "trò chơi"),
    ("ゴ", "go", "gô", "ゴルフ", "môn gôn"),
    ("ザ", "za", "za", "ピザ", "bánh pizza"),
    ("ジ", "ji", "ji", "ジュース", "nước ép"),
    ("ズ", "zu", "zu", "サイズ", "cỡ"),
    ("ゼ", "ze", "zê", "ゼロ", "số không"),
    ("ゾ", "zo", "zô", "ゾーン", "khu vực"),
    ("ダ", "da", "đa", "ダンス", "khiêu vũ"),
    ("ヂ", "ji", "ji (hiếm dùng)", "ヂ", "gần như không dùng"),
    ("ヅ", "zu", "zu (hiếm dùng)", "ヅ", "gần như không dùng"),
    ("デ", "de", "đê", "デパート", "cửa hàng bách hoá"),
    ("ド", "do", "đô", "ドア", "cửa ra vào"),
    ("バ", "ba", "ba", "バス", "xe buýt"),
    ("ビ", "bi", "bi", "ビール", "bia"),
    ("ブ", "bu", "bu", "ブラウス", "áo kiểu nữ"),
    ("ベ", "be", "bê", "ベッド", "cái giường"),
    ("ボ", "bo", "bô", "ボタン", "cái nút"),
    ("パ", "pa", "pa", "パン", "bánh mì"),
    ("ピ", "pi", "pi", "ピアノ", "đàn piano"),
    ("プ", "pu", "pu", "プール", "bể bơi"),
    ("ペ", "pe", "pê", "ペン", "cây bút"),
    ("ポ", "po", "pô", "ポケット", "cái túi áo"),
]

K_GHEP = [
    ("キャ", "kya", "kya", "キャンプ", "cắm trại"),
    ("キュ", "kyu", "kyu", "キューバ", "nước Cuba"),
    ("キョ", "kyo", "kyô", "キョロキョロ", "ngó nghiêng"),
    ("シャ", "sha", "sha", "シャワー", "vòi hoa sen"),
    ("シュ", "shu", "shu", "シュークリーム", "bánh su kem"),
    ("ショ", "sho", "shô", "ショップ", "cửa tiệm"),
    ("チャ", "cha", "cha", "チャンス", "cơ hội"),
    ("チュ", "chu", "chu", "チューリップ", "hoa tulip"),
    ("チョ", "cho", "chô", "チョコレート", "sô-cô-la"),
    ("ニャ", "nya", "nya", "ニャー", "tiếng mèo kêu"),
    ("ニュ", "nyu", "nyu", "ニュース", "bản tin"),
    ("ニョ", "nyo", "nyô", "ニョッキ", "món gnocchi"),
    ("ヒャ", "hya", "hya", "ヒャッ", "tiếng kêu giật mình"),
    ("ヒュ", "hyu", "hyu", "ヒューズ", "cầu chì"),
    ("ヒョ", "hyo", "hyô", "ヒョウ", "con báo"),
    ("ミャ", "mya", "mya", "ミャンマー", "nước Myanmar"),
    ("ミュ", "myu", "myu", "ミュージック", "âm nhạc"),
    ("ミョ", "myo", "myô", "ミョウ", "kỳ lạ"),
    ("リャ", "rya", "rya", "リャマ", "lạc đà không bướu"),
    ("リュ", "ryu", "ryu", "リュック", "ba lô"),
    ("リョ", "ryo", "ryô", "リョウ", "lượng"),
    ("ギャ", "gya", "gya", "ギャング", "băng nhóm"),
    ("ギュ", "gyu", "gyu", "ギュウギュウ", "chật cứng"),
    ("ギョ", "gyo", "gyô", "ギョーザ", "bánh gyoza"),
    ("ジャ", "ja", "ja", "ジャム", "mứt"),
    ("ジュ", "ju", "ju", "ジュース", "nước ép"),
    ("ジョ", "jo", "jô", "ジョギング", "chạy bộ"),
    ("ビャ", "bya", "bya", "ビャク", "bạch (trong từ ghép)"),
    ("ビュ", "byu", "byu", "ビュッフェ", "tiệc buffet"),
    ("ビョ", "byo", "byô", "ビョウ", "bệnh (trong từ ghép)"),
    ("ピャ", "pya", "pya", "ピャ", "ít dùng riêng"),
    ("ピュ", "pyu", "pyu", "コンピューター", "máy tính"),
    ("ピョ", "pyo", "pyô", "ピョンピョン", "nhảy tưng tưng"),
]


def muc(bang, loai):
    return [{"t": a, "d": a, "r": b, "v": c, "p": loai, "vd": d, "vdv": e}
            for a, b, c, d, e in bang]


BAI = [
    ("kana-h1", "Hiragana 1 — あ đến と",
     "Hai mươi chữ đầu của bảng Hiragana. Học thuộc hàng này là đọc được gần một nửa chữ thường gặp.",
     muc(H_GOC[:20], "hiragana")),
    ("kana-h2", "Hiragana 2 — な đến ほ",
     "Mười chữ hàng な và はの. Chú ý ふ đọc là fu chứ không phải hu.",
     muc(H_GOC[20:30], "hiragana")),
    ("kana-h3", "Hiragana 3 — ま đến ん",
     "Mười sáu chữ còn lại. を chỉ dùng làm trợ từ, ん không bao giờ đứng đầu từ.",
     muc(H_GOC[30:], "hiragana")),
    ("kana-h4", "Hiragana 4 — chữ biến âm",
     "Thêm hai dấu nháy thành âm đục (が ざ だ ば), thêm vòng tròn nhỏ thành âm bật hơi (ぱ).",
     muc(H_DUC, "hiragana biến âm")),
    ("kana-h5", "Hiragana 5 — âm ghép",
     "Chữ hàng い ghép với や ゆ よ viết nhỏ. Hai chữ nhưng chỉ đọc thành một nhịp.",
     muc(H_GHEP, "hiragana âm ghép")),
    ("kana-k1", "Katakana 1 — ア đến ト",
     "Katakana dùng để viết từ mượn và tên nước ngoài. Hai mươi chữ đầu.",
     muc(K_GOC[:20], "katakana")),
    ("kana-k2", "Katakana 2 — ナ đến ホ",
     "Mười chữ hàng ナ và ハ. Dễ nhầm ソ với ン, シ với ツ — chú ý hướng nét.",
     muc(K_GOC[20:30], "katakana")),
    ("kana-k3", "Katakana 3 — マ đến ン",
     "Mười sáu chữ còn lại. ヲ gần như không bao giờ gặp.",
     muc(K_GOC[30:], "katakana")),
    ("kana-k4", "Katakana 4 — chữ biến âm",
     "Quy tắc thêm dấu giống hệt Hiragana.",
     muc(K_DUC, "katakana biến âm")),
    ("kana-k5", "Katakana 5 — âm ghép",
     "Âm ghép của Katakana, hay gặp trong từ mượn tiếng Anh.",
     muc(K_GHEP, "katakana âm ghép")),
]


def main():
    ra = [{"id": i, "cap": "N5", "phan": "kana", "title": t, "note": n, "items": m}
          for i, t, n, m in BAI]
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    out = os.path.join(ROOT, "data", "kana.json")
    json.dump(ra, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    tong = sum(len(b["items"]) for b in ra)
    for b in ra:
        print("  %-9s %-34s %3d chữ" % (b["id"], b["title"], len(b["items"])))
    print("\n%d bài, %d chữ" % (len(ra), tong))

    # kiểm: không trùng chữ, không thiếu ô
    thay = {}
    loi = []
    for b in ra:
        for m in b["items"]:
            if not all(str(m[k]).strip() for k in ("t", "r", "v", "vd", "vdv")):
                loi.append("thiếu ô: %s trong %s" % (m["t"], b["id"]))
            if m["t"] in thay:
                loi.append("trùng chữ %s ở %s và %s" % (m["t"], thay[m["t"]], b["id"]))
            thay[m["t"]] = b["id"]
    print("Hiragana %d + Katakana %d"
          % (sum(len(b["items"]) for b in ra if b["id"].startswith("kana-h")),
             sum(len(b["items"]) for b in ra if b["id"].startswith("kana-k"))))
    print("LỖI:" if loi else "Không có lỗi.")
    for l in loi:
        print("  -", l)


if __name__ == "__main__":
    main()
