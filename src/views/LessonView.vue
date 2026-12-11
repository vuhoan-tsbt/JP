<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { cachCua } from '@/utils/constants'
import { chuan, boDau } from '@/utils/text'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import { useUi } from '@/composables/useUi'
import ProgressBar from '@/components/ProgressBar.vue'

const route = useRoute()
const router = useRouter()
const { timBai } = useData()
const { ST, mucDo, coSao, doiSao, tienDo, xoaTienDoBai } = useProgress()
const { napAm, phat, thoiPhat, docCaBai, isReadingAll, isPlaying, playbackRate, setRate } = useAudio()
const { bao, hoiLai, setFooter } = useUi()

const query = ref('')
const hideTranscript = ref(false)

const bai = computed(() => timBai(route.params.lessonId))
const td = computed(() => (bai.value ? tienDo(bai.value.items) : { thuoc: 0, hoc: 0, chua: 0, tong: 0 }))
const modes = computed(() => (bai.value ? cachCua(bai.value) : []))
const isListeningLesson = computed(() => bai.value?.phan === 'nghe')

watch(
  bai,
  val => {
    thoiPhat()
    query.value = ''
    hideTranscript.value = false
    if (val) {
      if (val.mp3) napAm(val.mp3)
      setFooter(
        val.phan === 'kana'
          ? 'Phần gõ chữ dùng romaji, không cần bàn phím tiếng Nhật. Gõ si hay shi đều được tính đúng.'
          : val.phan === 'nghe'
            ? 'Bật "Ẩn chữ Nhật" để tự luyện nghe chép hoặc shadowing theo từng câu.'
            : 'Phần gõ chữ dùng romaji. Gõ ou hay o, si hay shi đều tính là đúng.'
      )
    }
  },
  { immediate: true }
)

onUnmounted(() => {
  thoiPhat()
})

const filteredItems = computed(() => {
  if (!bai.value) return []
  const raw = query.value.trim()
  if (!raw) return bai.value.items
  const q = chuan(raw)
  const qNoAccent = boDau(raw)
  return bai.value.items.filter(m => {
    const joinedJa = `${m.t || ''} ${m.d || ''} ${m.vd || ''}`
    return (
      joinedJa.includes(raw) ||
      chuan(m.r).includes(q) ||
      chuan(m.v).includes(q) ||
      boDau(m.v).includes(qNoAccent) ||
      boDau(m.vdv || '').includes(qNoAccent)
    )
  })
})

function modeBest(modeId) {
  if (!bai.value) return ''
  if (modeId === 'ghep' && ST.ghep[bai.value.id]) {
    return `Kỷ lục ${ST.ghep[bai.value.id].toFixed(1)} giây`
  }
  if (modeId === 'kt' && ST.kt[bai.value.id]) {
    const r = ST.kt[bai.value.id]
    return `Lần trước ${r.diem}/${r.tong}`
  }
  return ''
}

function startMode(modeId) {
  if (!bai.value) return
  router.push({ name: 'study', params: { lessonId: bai.value.id, modeId } })
}

function toggleReadAll() {
  if (!bai.value) return
  docCaBai(bai.value.items, { viDu: isListeningLesson.value })
}

function confirmReset() {
  if (!bai.value) return
  hoiLai(
    'Xoá tiến độ bài này?',
    `${bai.value.items.length} mục sẽ về lại mức chưa học. Ngôi sao vẫn giữ.`,
    'Xoá',
    () => {
      xoaTienDoBai(bai.value)
      bao('Đã xoá tiến độ.')
    }
  )
}
</script>

<template>
  <div v-if="bai">
    <div class="hero" style="padding: 22px 0 10px">
      <h1 style="font-size: clamp(22px, 4.4vw, 32px)">{{ bai.title }}</h1>
      <ProgressBar
        :thuoc="td.thuoc"
        :hoc="td.hoc"
        :tong="td.tong"
        max-width="420px"
        style="margin-top: 10px"
      />
      <div class="legend" style="margin-top: 7px">
        <span><span class="dot ok"></span>{{ td.thuoc }} đã thuộc</span>
        <span><span class="dot go"></span>{{ td.hoc }} đang học</span>
        <span><span class="dot no"></span>{{ td.chua }} chưa học</span>
      </div>
    </div>

    <div v-if="bai.note" class="ly">
      <h4>Cần nhớ</h4>
      <p>{{ bai.note }}</p>
    </div>

    <div v-for="(l, idx) in bai.ly || []" :key="idx" class="ly">
      <h4>{{ l.tieu_de }}</h4>
      <p>{{ l.noi_dung }}</p>
      <div v-if="l.vi_du && l.vi_du.length" class="vd">
        <div v-for="(v, vi) in l.vi_du" :key="vi">
          <b class="ja">{{ v.ja }}</b>
          <span>{{ v.vi }}</span>
        </div>
      </div>
    </div>

    <div class="modes">
      <button
        v-for="c in modes"
        :key="c.id"
        class="mode"
        @click="startMode(c.id)"
      >
        <span class="t">{{ c.t }}</span>
        <span class="d">{{ c.d }}</span>
        <span v-if="modeBest(c.id)" class="best">{{ modeBest(c.id) }}</span>
      </button>
    </div>

    <div class="tools">
      <input
        v-model="query"
        class="search"
        placeholder="Tìm chữ, romaji hoặc nghĩa…"
        autocomplete="off"
        spellcheck="false"
      />
      <button class="btn ghost sm" :class="{ on: isReadingAll }" @click="toggleReadAll">
        {{ isReadingAll ? '⏹ Dừng đọc' : isListeningLesson ? '🔊 Nghe cả bài' : '🔊 Đọc cả bài' }}
      </button>
      <template v-if="isListeningLesson">
        <button
          v-for="r in [0.75, 1, 1.25]"
          :key="r"
          class="btn ghost sm"
          :class="{ on: playbackRate === r }"
          @click="setRate(r)"
        >
          {{ r }}x
        </button>
        <button
          class="btn ghost sm"
          :class="{ on: hideTranscript }"
          @click="hideTranscript = !hideTranscript"
        >
          {{ hideTranscript ? 'Hiện chữ Nhật' : 'Ẩn chữ Nhật' }}
        </button>
      </template>
      <button class="btn ghost sm" @click="confirmReset">Xoá tiến độ bài này</button>
    </div>

    <div class="rows">
      <div v-for="(m, idx) in filteredItems" :key="idx" class="row">
        <span class="no">
          <span class="lvl" :class="`l${mucDo(m)}`"></span>
        </span>

        <template v-if="isListeningLesson">
          <span class="jp ja" style="white-space: normal">
            <template v-if="!hideTranscript">{{ m.vd }}</template>
            <span v-else style="color: var(--ink-3); font-size: 14px; font-family: var(--f-body)">
              [Đã ẩn câu — bấm 🔊 để nghe]
            </span>
            <small v-if="!hideTranscript">{{ m.t }} · {{ m.r }}</small>
          </span>
          <span class="vi">
            {{ m.vdv }}
            <em v-if="!hideTranscript">{{ m.v }}</em>
          </span>
        </template>

        <template v-else>
          <span class="jp ja">
            {{ m.t }}
            <small v-if="m.d && m.d !== m.t">{{ m.d }}</small>
          </span>
          <span class="vi">
            {{ m.v }}
            <em>
              <template v-if="m.on || m.kun">{{ m.on || '–' }} · {{ m.kun || '–' }} · </template>{{ m.r }}<template v-if="m.vd"> · {{ m.vd }} = {{ m.vdv || '' }}</template>
            </em>
          </span>
        </template>

        <span class="act">
          <button
            class="mini speak"
            :class="{ on: isPlaying(m, isListeningLesson) }"
            :title="isListeningLesson ? 'Nghe câu' : 'Nghe'"
            @click="phat(m, isListeningLesson)"
          >
            🔊
          </button>
          <button
            v-if="m.vd && !isListeningLesson"
            class="mini speak"
            :class="{ on: isPlaying(m, true) }"
            title="Nghe từ ví dụ"
            @click="phat(m, true)"
          >
            例
          </button>
          <button
            v-else-if="isListeningLesson"
            class="mini speak"
            :class="{ on: isPlaying(m, false) }"
            title="Nghe từ khoá"
            @click="phat(m, false)"
          >
            語
          </button>
          <button
            class="mini"
            :class="{ on: coSao(m) }"
            title="Đánh dấu sao"
            @click="doiSao(m)"
          >
            ★
          </button>
        </span>
      </div>

      <div v-if="!filteredItems.length" style="padding: 24px 6px; color: var(--ink-3)">
        Không có mục nào khớp.
      </div>
    </div>
  </div>

  <div v-else class="empty-box">
    <h3>Không tìm thấy bài học</h3>
    <p>Bài học này không tồn tại hoặc đường dẫn chưa đúng.</p>
    <router-link :to="{ name: 'level', params: { cap: 'N5' } }" class="btn">Về trang N5</router-link>
  </div>
</template>
