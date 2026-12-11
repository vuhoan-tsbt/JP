import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const ROOT_DIR = fileURLToPath(new URL('.', import.meta.url))
const AUDIO_DIR = path.resolve(ROOT_DIR, 'audio')

/**
 * Serves existing ./audio/*.mp3 at /audio/* during dev & preview
 * and copies ./audio into dist/audio on production build,
 * keeping existing Python audio scripts (thu_am.py, kiem_tra.py) intact.
 */
function localAudioPlugin() {
  const serveAudio = (req, res, next) => {
    const urlPath = (req.url || '').split('?')[0]
    if (!urlPath.startsWith('/audio/')) return next()
    const fileName = path.basename(decodeURIComponent(urlPath))
    const filePath = path.join(AUDIO_DIR, fileName)
    if (!fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
      res.statusCode = 404
      res.end('Not found')
      return
    }
    const stat = fs.statSync(filePath)
    const range = req.headers.range
    res.setHeader('Accept-Ranges', 'bytes')
    res.setHeader('Content-Type', 'audio/mpeg')
    res.setHeader('Cache-Control', 'public, max-age=3600')
    if (range) {
      const match = /bytes=(\d+)-(\d*)/.exec(range)
      if (match) {
        const start = parseInt(match[1], 10)
        const end = match[2] ? Math.min(parseInt(match[2], 10), stat.size - 1) : stat.size - 1
        if (start < stat.size) {
          res.statusCode = 206
          res.setHeader('Content-Range', `bytes ${start}-${end}/${stat.size}`)
          res.setHeader('Content-Length', end - start + 1)
          fs.createReadStream(filePath, { start, end }).pipe(res)
          return
        }
      }
    }
    res.setHeader('Content-Length', stat.size)
    fs.createReadStream(filePath).pipe(res)
  }

  return {
    name: 'local-audio-plugin',
    configureServer(server) {
      server.middlewares.use(serveAudio)
    },
    configurePreviewServer(server) {
      server.middlewares.use(serveAudio)
    },
    closeBundle() {
      const distAudio = path.resolve(ROOT_DIR, 'dist', 'audio')
      if (fs.existsSync(AUDIO_DIR)) {
        fs.mkdirSync(distAudio, { recursive: true })
        for (const file of fs.readdirSync(AUDIO_DIR)) {
          if (file.endsWith('.mp3')) {
            const src = path.join(AUDIO_DIR, file)
            const dest = path.join(distAudio, file)
            if (!fs.existsSync(dest) || fs.statSync(src).size !== fs.statSync(dest).size) {
              fs.copyFileSync(src, dest)
            }
          }
        }
      }
    }
  }
}

export default defineConfig({
  base: '/JP/',
  plugins: [vue(), localAudioPlugin()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
      '@data': fileURLToPath(new URL('./data', import.meta.url))
    }
  },
  build: {
    chunkSizeWarningLimit: 2000,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules')) return 'vendor'
          if (id.includes(`${path.sep}data${path.sep}`) || id.includes('/data/')) {
            if (id.includes('n5-')) return 'data-n5'
            if (id.includes('n4-')) return 'data-n4'
            if (id.includes('n3-')) return 'data-n3'
            return 'data-common'
          }
        }
      }
    }
  },
  server: {
    port: 5173
  }
})
