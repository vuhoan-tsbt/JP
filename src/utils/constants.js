export const CAPS = ['N5', 'N4', 'N3']

export const MUC_TIEU = {
  N5: { tu: 800, kanji: 100, nguphap: 100 },
  N4: { tu: 1500, kanji: 180, nguphap: 150 },
  N3: { tu: 3700, kanji: 370, nguphap: 180 }
}

export const CAP_DUOI = {
  N5: ['N5'],
  N4: ['N5', 'N4'],
  N3: ['N5', 'N4', 'N3']
}

export const GIOI_THIEU = {
  N5: 'Bắt đầu từ hai bảng chữ. Thuộc mặt chữ rồi mới sang từ vựng, lúc đó học nhanh hơn hẳn.',
  N4: 'Mức tiếp theo sau N5: nhiều kanji hơn, câu dài hơn, bắt đầu có thể đọc đoạn ngắn.',
  N3: 'Mức bản lề để đi làm được: từ vựng trừu tượng, ngữ pháp nhiều sắc thái.'
}

export const PHAN = [
  { id: 'kana',    k: 'あ', t: 'Bảng chữ',   d: 'Hiragana và Katakana, 208 chữ kèm từ ví dụ.' },
  { id: 'tu',      k: '語', t: 'Từ vựng',    d: 'Từ theo chủ đề, có kanji, cách đọc, romaji và câu ví dụ.' },
  { id: 'kanji',   k: '漢', t: 'Kanji',      d: 'Âm On, âm Kun, số nét, bộ thủ và từ ghép hay gặp.' },
  { id: 'nguphap', k: '文', t: 'Ngữ pháp',   d: 'Mỗi mẫu câu một thẻ: công thức, cách dùng, ví dụ.' },
  { id: 'nghe',    k: '聴', t: 'Luyện nghe', d: 'Nghe câu ví dụ giọng Nhật thật, chọn nghĩa và luyện phản xạ.' },
  { id: 'kiemtra', k: '試', t: 'Kiểm tra',   d: 'Đề trộn theo dạng thi JLPT.' }
]

export const CACH = [
  { id: 'the',       t: 'Thẻ ghi nhớ',   d: 'Lật thẻ hai mặt, tự đánh giá thuộc hay chưa.' },
  { id: 'hoc',       t: 'Học',           d: 'Chọn đáp án rồi gõ lại, lặp đến khi thuộc.' },
  { id: 'viet',      t: 'Viết romaji',   d: 'Nhìn nghĩa, gõ cách đọc bằng chữ La-tinh.' },
  { id: 'nghe',      t: 'Nghe chép',     d: 'Nghe giọng Nhật rồi gõ lại cách đọc.' },
  { id: 'ghep',      t: 'Ghép thẻ',      d: 'Ghép chữ với nghĩa, tính giờ.' },
  { id: 'kt',        t: 'Kiểm tra',      d: 'Đề trộn, chấm một lượt.' },
  { id: 'nghe-hieu', t: 'Nghe hiểu câu', d: 'Nghe nguyên câu tiếng Nhật, chọn bản dịch đúng.' }
]

export function cachCua(bai) {
  if (!bai) return []
  if (bai.phan === 'nghe') {
    return [
      CACH.find(c => c.id === 'nghe-hieu'),
      CACH.find(c => c.id === 'nghe'),
      CACH.find(c => c.id === 'the'),
      CACH.find(c => c.id === 'kt')
    ]
  }
  if (bai.phan === 'kiemtra') {
    return [CACH.find(c => c.id === 'kt'), CACH.find(c => c.id === 'ghep')]
  }
  if (bai.phan === 'nguphap') {
    return CACH.filter(c => !['viet', 'nghe', 'nghe-hieu'].includes(c.id)).map(c =>
      c.id === 'hoc' ? { ...c, d: 'Chọn mẫu câu đúng, lặp đến khi thuộc.' } : c
    )
  }
  return CACH.filter(c => c.id !== 'nghe-hieu')
}

/* Cấu trúc bảng 50 âm (Gojūon), Biến âm và Âm ghép cho tab Bảng chữ Kana */
export const KANA_GROUPS = {
  hiragana: {
    label: 'Hiragana',
    basic: [
      ['あ', 'い', 'う', 'え', 'お'],
      ['か', 'き', 'く', 'け', 'こ'],
      ['さ', 'し', 'す', 'せ', 'そ'],
      ['た', 'ち', 'つ', 'て', 'と'],
      ['な', 'に', 'ぬ', 'ね', 'の'],
      ['は', 'ひ', 'ふ', 'へ', 'ほ'],
      ['ま', 'み', 'む', 'め', 'も'],
      ['や', null, 'ゆ', null, 'よ'],
      ['ら', 'り', 'る', 'れ', 'ろ'],
      ['わ', null, null, null, 'を'],
      ['ん', null, null, null, null]
    ],
    dakuon: [
      ['が', 'ぎ', 'ぐ', 'げ', 'ご'],
      ['ざ', 'じ', 'ず', 'ぜ', 'ぞ'],
      ['だ', 'ぢ', 'づ', 'で', 'ど'],
      ['ば', 'び', 'ぶ', 'べ', 'ぼ'],
      ['ぱ', 'ぴ', 'ぷ', 'ぺ', 'ぽ']
    ],
    youon: [
      ['きゃ', 'きゅ', 'きょ'],
      ['しゃ', 'しゅ', 'しょ'],
      ['ちゃ', 'ちゅ', 'ちょ'],
      ['にゃ', 'にゅ', 'にょ'],
      ['ひゃ', 'ひゅ', 'ひょ'],
      ['みゃ', 'みゅ', 'みょ'],
      ['りゃ', 'りゅ', 'りょ'],
      ['ぎゃ', 'ぎゅ', 'ぎょ'],
      ['じゃ', 'じゅ', 'じょ'],
      ['びゃ', 'びゅ', 'びょ'],
      ['ぴゃ', 'ぴゅ', 'ぴょ']
    ]
  },
  katakana: {
    label: 'Katakana',
    basic: [
      ['ア', 'イ', 'ウ', 'エ', 'オ'],
      ['カ', 'キ', 'ク', 'ケ', 'コ'],
      ['サ', 'シ', 'ス', 'セ', 'ソ'],
      ['タ', 'チ', 'ツ', 'テ', 'ト'],
      ['ナ', 'ニ', 'ヌ', 'ネ', 'ノ'],
      ['ハ', 'ヒ', 'フ', 'ヘ', 'ホ'],
      ['マ', 'ミ', 'ム', 'メ', 'モ'],
      ['ヤ', null, 'ユ', null, 'ヨ'],
      ['ラ', 'リ', 'ル', 'レ', 'ロ'],
      ['ワ', null, null, null, 'ヲ'],
      ['ン', null, null, null, null]
    ],
    dakuon: [
      ['ガ', 'ギ', 'グ', 'ゲ', 'ゴ'],
      ['ザ', 'ジ', 'ズ', 'ゼ', 'ゾ'],
      ['ダ', 'ヂ', 'ヅ', 'デ', 'ド'],
      ['バ', 'ビ', 'ブ', 'ベ', 'ボ'],
      ['パ', 'ピ', 'プ', 'ペ', 'ポ']
    ],
    youon: [
      ['キャ', 'キュ', 'キョ'],
      ['シャ', 'シュ', 'ショ'],
      ['チャ', 'チュ', 'チョ'],
      ['ニャ', 'ニュ', 'ニョ'],
      ['ヒャ', 'ヒュ', 'ヒョ'],
      ['ミャ', 'ミュ', 'ミョ'],
      ['リャ', 'リュ', 'リョ'],
      ['ギャ', 'ギュ', 'ギョ'],
      ['ジャ', 'ジュ', 'ジョ'],
      ['ビャ', 'ビュ', 'ビョ'],
      ['ピャ', 'ピュ', 'ピョ']
    ]
  }
}
