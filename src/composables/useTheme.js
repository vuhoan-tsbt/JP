import { ref } from 'vue'

const THEME_KEY = 'tiengnhat.theme'

function getInitialTheme() {
  try {
    const saved = localStorage.getItem(THEME_KEY)
    if (saved === 'dark' || saved === 'light') return saved
  } catch {}
  return null
}

const theme = ref(getInitialTheme())

function applyTheme(val) {
  if (val) {
    document.documentElement.setAttribute('data-theme', val)
  } else {
    document.documentElement.removeAttribute('data-theme')
  }
}

applyTheme(theme.value)

export function useTheme() {
  const isDark = () => {
    if (theme.value) return theme.value === 'dark'
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
  }

  const toggleTheme = () => {
    const next = isDark() ? 'light' : 'dark'
    theme.value = next
    applyTheme(next)
    try {
      localStorage.setItem(THEME_KEY, next)
    } catch {}
  }

  return {
    theme,
    isDark,
    toggleTheme
  }
}
