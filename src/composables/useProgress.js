import { reactive, computed } from 'vue'
import { khoa } from '@/utils/text'

const KHO = 'tiengnhat.v1'

function loadState() {
  try {
    const raw = JSON.parse(localStorage.getItem(KHO))
    return Object.assign({ m: {}, sao: {}, ghep: {}, kt: {} }, raw || {})
  } catch {
    return { m: {}, sao: {}, ghep: {}, kt: {} }
  }
}

const ST = reactive(loadState())

function luu() {
  try {
    localStorage.setItem(KHO, JSON.stringify(ST))
  } catch {
    // ignore storage quota errors
  }
}

export function useProgress() {
  const mucDo = m => (m ? ST.m[khoa(m)] || 0 : 0)

  const datMuc = (m, n) => {
    if (!m) return
    const val = Math.max(0, Math.min(2, n))
    if (val === 0) {
      delete ST.m[khoa(m)]
    } else {
      ST.m[khoa(m)] = val
    }
    luu()
  }

  const coSao = m => (m ? !!ST.sao[khoa(m)] : false)

  const doiSao = m => {
    if (!m) return false
    const k = khoa(m)
    if (ST.sao[k]) {
      delete ST.sao[k]
      luu()
      return false
    } else {
      ST.sao[k] = 1
      luu()
      return true
    }
  }

  const tienDo = ms => {
    let thuoc = 0
    let hoc = 0
    for (const m of ms) {
      const x = mucDo(m)
      if (x >= 2) thuoc++
      else if (x === 1) hoc++
    }
    return { thuoc, hoc, chua: ms.length - thuoc - hoc, tong: ms.length }
  }

  const luuGhep = (baiId, giay) => {
    if (!baiId) return false
    const cu = ST.ghep[baiId]
    const kl = !cu || giay < cu
    if (kl) {
      ST.ghep[baiId] = +giay.toFixed(1)
      luu()
    }
    return { kl, cu }
  }

  const luuKT = (baiId, diem, tong) => {
    if (!baiId) return
    ST.kt[baiId] = { diem, tong, luc: Date.now() }
    luu()
  }

  const xoaTienDoBai = bai => {
    if (!bai || !bai.items) return
    for (const m of bai.items) {
      delete ST.m[khoa(m)]
    }
    luu()
  }

  const xoaTatCa = () => {
    ST.m = {}
    ST.sao = {}
    ST.ghep = {}
    ST.kt = {}
    luu()
  }

  const xuatDuLieu = () =>
    JSON.stringify(
      {
        version: 1,
        exportedAt: new Date().toISOString(),
        data: { m: ST.m, sao: ST.sao, ghep: ST.ghep, kt: ST.kt }
      },
      null,
      2
    )

  const nhapDuLieu = jsonStr => {
    const parsed = JSON.parse(jsonStr)
    const src = parsed?.data || parsed
    if (!src || typeof src !== 'object') throw new Error('Định dạng JSON không hợp lệ')
    ST.m = typeof src.m === 'object' && src.m ? { ...src.m } : {}
    ST.sao = typeof src.sao === 'object' && src.sao ? { ...src.sao } : {}
    ST.ghep = typeof src.ghep === 'object' && src.ghep ? { ...src.ghep } : {}
    ST.kt = typeof src.kt === 'object' && src.kt ? { ...src.kt } : {}
    luu()
  }

  const totalStarred = computed(() => Object.keys(ST.sao).length)
  const totalInProgress = computed(
    () => Object.values(ST.m).filter(v => v === 1).length
  )
  const totalMastered = computed(
    () => Object.values(ST.m).filter(v => v >= 2).length
  )

  return {
    ST,
    mucDo,
    datMuc,
    coSao,
    doiSao,
    tienDo,
    luuGhep,
    luuKT,
    xoaTienDoBai,
    xoaTatCa,
    xuatDuLieu,
    nhapDuLieu,
    totalStarred,
    totalInProgress,
    totalMastered
  }
}
