export const khoa = m => `${m.t}|${m.r}`

export function tron(arr) {
  const r = arr.slice()
  for (let i = r.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[r[i], r[j]] = [r[j], r[i]]
  }
  return r
}

export function chuan(s) {
  return String(s || '')
    .toLowerCase()
    .trim()
    .replace(/[^\p{L}\p{N}'\s-]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim()
}

/* Romaji gõ kiểu nào cũng nhận: si/shi, ti/chi, tu/tsu, hu/fu, zi/ji, n'/n */
export function chuanRomaji(s) {
  let t = chuan(s).replace(/[\s-]/g, '')
  const doi = [
    [/shi/g, 'si'], [/chi/g, 'ti'], [/tsu/g, 'tu'], [/fu/g, 'hu'],
    [/ji/g, 'zi'], [/sha/g, 'sya'], [/shu/g, 'syu'], [/sho/g, 'syo'],
    [/cha/g, 'tya'], [/chu/g, 'tyu'], [/cho/g, 'tyo'],
    [/ja/g, 'zya'], [/ju/g, 'zyu'], [/jo/g, 'zyo'],
    [/ou/g, 'o'], [/oo/g, 'o'], [/uu/g, 'u'], [/ee/g, 'e'], [/ei/g, 'e'], [/aa/g, 'a'], [/ii/g, 'i'],
    [/wo/g, 'o'], [/nn/g, 'n'], [/'/g, '']
  ]
  for (const [re, to] of doi) {
    t = t.replace(re, to)
  }
  return t
}

/* Đáp án có thể nhiều cách đọc, ngăn bằng dấu / — gõ cách nào cũng tính đúng */
export function dungRomaji(nhap, dap) {
  const v = chuanRomaji(nhap)
  if (!v) return false
  return String(dap)
    .split('/')
    .map(chuanRomaji)
    .filter(Boolean)
    .includes(v)
}

export function boDau(s) {
  return String(s || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .toLowerCase()
}
