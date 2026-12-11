import { CAPS, CAP_DUOI } from '@/utils/constants'
import { khoa } from '@/utils/text'

const rawModules = import.meta.glob('../../data/*.json', { eager: true })

function buildDataset() {
  const sortedPaths = Object.keys(rawModules).sort()
  const baseLessons = []

  for (const path of sortedPaths) {
    const mod = rawModules[path]
    const arr = Array.isArray(mod.default) ? mod.default : []
    for (const rawBai of arr) {
      const items = (rawBai.items || []).map(m => ({
        ...m,
        _mp3: rawBai.mp3 || null,
        _baiId: rawBai.id,
        _baiTitle: rawBai.title,
        _cap: rawBai.cap,
        _phan: rawBai.phan
      }))
      baseLessons.push({
        ...rawBai,
        items
      })
    }
  }

  // Tạo tự động các bài Luyện nghe (nghe) cho N5, N4, N3 từ các câu ví dụ đã thu âm thật (va / val)
  const listeningLessons = []
  for (const cap of CAPS) {
    const sources = baseLessons.filter(
      b => b.cap === cap && (b.phan === 'tu' || b.phan === 'nguphap') && b.mp3
    )
    // Gom 2 bài nguồn thành 1 bài luyện nghe ~24 câu có đầy đủ câu ví dụ & mốc âm thanh
    let idx = 1
    for (let i = 0; i < sources.length; i += 2) {
      const group = sources.slice(i, i + 2)
      const candidates = []
      const seen = new Set()
      for (const src of group) {
        for (const m of src.items) {
          if (m.vd && m.vdv && m.va !== undefined && m.val > 0.3 && !seen.has(m.vd)) {
            seen.add(m.vd)
            candidates.push({
              ...m,
              _isListening: true
            })
          }
        }
      }
      if (candidates.length < 6) continue
      // Chọn tối đa 24 câu phân bố đều từ nhóm bài
      const step = candidates.length > 24 ? candidates.length / 24 : 1
      const picked = []
      for (let k = 0; k < Math.min(24, candidates.length); k++) {
        picked.push(candidates[Math.floor(k * step)])
      }
      const cleanTitle = s =>
        s.replace(/^(Bài|Ngữ pháp)\s+\d+\s*[—-]\s*/i, '').trim()
      const label = group.map(g => cleanTitle(g.title)).join(' & ')
      const dur = picked.reduce((acc, x) => acc + (x.val || 0), 0)
      listeningLessons.push({
        id: `${cap.toLowerCase()}-nghe-${String(idx).padStart(2, '0')}`,
        cap,
        phan: 'nghe',
        title: `Nghe ${String(idx).padStart(2, '0')} — ${label}`,
        note: `Gồm ${picked.length} câu hội thoại & ví dụ ngắn giọng Nhật thu sẵn (${cap}). Hãy nghe không nhìn chữ trước, rồi mới xem phụ đề.`,
        dur: Math.round(dur),
        mp3: group[0].mp3,
        items: picked
      })
      idx++
    }
  }

  const allLessons = [...baseLessons, ...listeningLessons]

  // Map tra cứu nhanh theo id bài
  const lessonById = new Map()
  for (const b of allLessons) {
    lessonById.set(b.id, b)
  }

  // Map tra cứu Kana (208 chữ) cho tab Bảng chữ trực quan
  const kanaMap = new Map()
  for (const b of baseLessons) {
    if (b.phan !== 'kana') continue
    for (const m of b.items) {
      if (!kanaMap.has(m.t)) {
        kanaMap.set(m.t, m)
      }
    }
  }

  // Danh sách mục duy nhất (ưu tiên tu -> kanji -> nguphap -> kana, bỏ trùng từ kiemtra/nghe)
  const uniqueItems = []
  const seenKeys = new Set()
  const priorityOrder = ['tu', 'kanji', 'nguphap', 'kana']
  for (const phan of priorityOrder) {
    for (const b of baseLessons) {
      if (b.phan !== phan) continue
      for (const m of b.items) {
        const k = khoa(m)
        if (!seenKeys.has(k)) {
          seenKeys.add(k)
          uniqueItems.push(m)
        }
      }
    }
  }

  return {
    allLessons,
    baseLessons,
    lessonById,
    kanaMap,
    uniqueItems
  }
}

const dataset = buildDataset()

export function useData() {
  const baiCua = (cap, phan) =>
    dataset.allLessons.filter(b => b.cap === cap && b.phan === phan)

  const mucCua = (cap, phan) =>
    baiCua(cap, phan).reduce((acc, b) => acc.concat(b.items), [])

  const mucDon = (cap, phan) => {
    const s = new Set()
    ;(CAP_DUOI[cap] || [cap]).forEach(c => {
      mucCua(c, phan).forEach(m => s.add(m.t))
    })
    return s.size
  }

  const timBai = id => dataset.lessonById.get(id) || null

  return {
    allLessons: dataset.allLessons,
    baseLessons: dataset.baseLessons,
    uniqueItems: dataset.uniqueItems,
    kanaMap: dataset.kanaMap,
    baiCua,
    mucCua,
    mucDon,
    timBai
  }
}
