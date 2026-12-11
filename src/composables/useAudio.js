import { ref } from 'vue'
import { khoa } from '@/utils/text'

const au = typeof Audio !== 'undefined' ? new Audio() : null
if (au) {
  au.preload = 'auto'
}

const playbackRate = ref(1)
const playingId = ref('')
const isReadingAll = ref(false)

let currentMp3 = ''
let audioBroken = false
let stopTimer = null
let readAllTimer = null
let playToken = 0

if (au) {
  au.addEventListener('error', () => {
    audioBroken = true
    playingId.value = ''
  })
}

const hasTTS = typeof window !== 'undefined' && 'speechSynthesis' in window

function speakFallback(text) {
  if (!hasTTS || !text) return
  try {
    window.speechSynthesis.cancel()
    const u = new SpeechSynthesisUtterance(text)
    const voices = window.speechSynthesis.getVoices() || []
    const v = voices.find(x => /^ja/i.test(x.lang))
    if (v) {
      u.voice = v
      u.lang = v.lang
    } else {
      u.lang = 'ja-JP'
    }
    u.rate = 0.85 * playbackRate.value
    u.onend = () => {
      playingId.value = ''
    }
    window.speechSynthesis.speak(u)
  } catch {
    // ignore TTS errors
  }
}

function getAudioUrl(mp3) {
  return `audio/${mp3}`
}

function playSegment(mp3, start, duration, idKey) {
  if (!au) return
  const token = ++playToken
  clearTimeout(stopTimer)
  playingId.value = idKey

  const startPlayback = () => {
    if (token !== playToken) return
    try {
      au.playbackRate = playbackRate.value
      au.currentTime = Math.max(0, start + 0.02)
      const p = au.play()
      if (p && p.catch) p.catch(() => {})
      const ms = Math.max(250, (duration * 1000) / playbackRate.value)
      stopTimer = setTimeout(() => {
        if (token !== playToken) return
        try {
          au.pause()
        } catch {}
        playingId.value = ''
      }, ms)
    } catch {
      playingId.value = ''
    }
  }

  if (currentMp3 !== mp3 || audioBroken) {
    currentMp3 = mp3
    audioBroken = false
    au.src = getAudioUrl(mp3)
    au.load()
    const onReady = () => {
      au.removeEventListener('canplay', onReady)
      au.removeEventListener('loadedmetadata', onReady)
      startPlayback()
    }
    au.addEventListener('canplay', onReady, { once: true })
    au.addEventListener('loadedmetadata', onReady, { once: true })
  } else if (au.readyState >= 1) {
    startPlayback()
  } else {
    au.addEventListener('loadedmetadata', startPlayback, { once: true })
  }
}

export function useAudio() {
  const napAm = mp3 => {
    if (!au) return
    if (!mp3) return
    if (currentMp3 === mp3 && !audioBroken) return
    currentMp3 = mp3
    audioBroken = false
    au.src = getAudioUrl(mp3)
    au.load()
  }

  const thoiPhat = () => {
    playToken++
    clearTimeout(stopTimer)
    clearTimeout(readAllTimer)
    isReadingAll.value = false
    playingId.value = ''
    if (au) {
      try {
        au.pause()
      } catch {}
    }
    if (hasTTS) {
      try {
        window.speechSynthesis.cancel()
      } catch {}
    }
  }

  const phat = (m, viDu = false, mp3Override = null) => {
    if (!m) return
    const mp3 = mp3Override || m._mp3 || currentMp3
    const bd = viDu ? m.va : m.a
    const dai = viDu ? m.val : m.al
    const idKey = `${khoa(m)}:${viDu ? 'vd' : 'w'}`

    if (!mp3 || bd === undefined || !dai) {
      playingId.value = idKey
      speakFallback(viDu ? m.vd : m.d || m.t)
      return
    }
    playSegment(mp3, bd, dai, idKey)
  }

  const setRate = rate => {
    playbackRate.value = rate
    if (au) au.playbackRate = rate
  }

  const docCaBai = (items, { viDu = false, mp3Override = null } = {}) => {
    if (isReadingAll.value) {
      thoiPhat()
      return
    }
    if (!items || !items.length) return
    thoiPhat()
    isReadingAll.value = true
    const list = items.slice()
    let i = 0
    const next = () => {
      if (!isReadingAll.value || i >= list.length) {
        isReadingAll.value = false
        playingId.value = ''
        return
      }
      const m = list[i++]
      phat(m, viDu, mp3Override)
      const dur = viDu ? m.val || 1.6 : m.al || 0.8
      const waitMs = Math.max(600, (dur * 1000) / playbackRate.value + 380)
      readAllTimer = setTimeout(next, waitMs)
    }
    next()
  }

  const isPlaying = (m, viDu = false) =>
    playingId.value === `${khoa(m)}:${viDu ? 'vd' : 'w'}`

  return {
    playbackRate,
    playingId,
    isReadingAll,
    napAm,
    phat,
    thoiPhat,
    setRate,
    docCaBai,
    isPlaying
  }
}
