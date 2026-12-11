<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { khoa, tron } from '@/utils/text'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import { useUi } from '@/composables/useUi'
import ResultCard from '@/components/ResultCard.vue'

const props = defineProps({
  items: { type: Array, required: true }
})

const emit = defineEmits(['progress', 'back'])

const { mucDo, datMuc } = useProgress()
const { phat, thoiPhat, playbackRate, setRate } = useAudio()
const { setFooter } = useUi()

const ds = ref([])
const i = ref(0)
const diem = ref(0)
const sai = ref([])
const options = ref([])
const pickedIdx = ref(null)
const showTranscript = ref(false)
const feedback = ref(null)

const done = computed(() => ds.value.length > 0 && i.value >= ds.value.length)
const current = computed(() => (!done.value ? ds.value[i.value] : null))

function start() {
  const valid = props.items.filter(m => m.vd && m.vdv)
  ds.value = tron(valid.length ? valid : props.items)
  i.value = 0
  diem.value = 0
  sai.value = []
  ask()
}

function ask() {
  feedback.value = null
  pickedIdx.value = null
  showTranscript.value = false
  if (i.value >= ds.value.length) {
    emit('progress', { done: ds.value.length, total: ds.value.length })
    return
  }
  emit('progress', { done: i.value, total: ds.value.length })
  const m = ds.value[i.value]
  const pool = ds.value.filter(x => khoa(x) !== khoa(m) && (x.vdv || x.v) !== (m.vdv || m.v))
  options.value = tron([m, ...tron(pool).slice(0, 3)])
  phat(m, !!m.vd)
}

function choose(idx) {
  if (feedback.value || !current.value) return
  pickedIdx.value = idx
  const m = current.value
  const ok = khoa(options.value[idx]) === khoa(m)
  feedback.value = { ok, item: m }
  showTranscript.value = true
  if (ok) {
    diem.value++
    datMuc(m, Math.max(mucDo(m), 1))
  } else {
    sai.value.push(m)
    datMuc(m, 0)
  }
}

function goNext() {
  i.value++
  ask()
}

function onKey(e) {
  if (done.value) return
  if (e.key.toLowerCase() === 'r' && current.value) {
    phat(current.value, !!current.value.vd)
    return
  }
  if (feedback.value && e.key === 'Enter') {
    e.preventDefault()
    goNext()
    return
  }
  if (!feedback.value) {
    const n = Number(e.key)
    if (n >= 1 && n <= options.value.length) choose(n - 1)
  }
}

onMounted(() => {
  setFooter('Nghe câu tiếng Nhật và chọn bản dịch đúng. Phím R để nghe lại, phím 1–4 để chọn, Enter sang câu tiếp.')
  window.addEventListener('keydown', onKey)
  start()
})

onUnmounted(() => {
  thoiPhat()
  window.removeEventListener('keydown', onKey)
})
</script>

<template>
  <div v-if="done">
    <ResultCard
      :tieu-de="diem === ds.length ? 'Nghe hiểu xuất sắc!' : 'Hoàn thành bài luyện nghe'"
      :diem="diem"
      :tong="ds.length"
      :loi="
        diem / ds.length >= 0.8
          ? 'Khả năng bắt ý câu tiếng Nhật rất tốt.'
          : 'Nghe lại các câu sai ở tốc độ 0.75x rồi thử lại một lượt.'
      "
      :sai="sai"
      again-label="Nghe lại từ đầu"
      @again="start"
      @back="$emit('back')"
    />
  </div>

  <div v-else-if="current" class="qbox">
    <div class="ask">Nghe câu tiếng Nhật và chọn nghĩa đúng</div>

    <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin: 16px 0 8px">
      <button class="btn" style="padding: 13px 22px; font-size: 17px" @click="phat(current, true)">
        🔊 Nghe câu
      </button>
      <button class="btn ghost sm" @click="phat(current, false)">
        Từ khoá
      </button>
      <div style="display: flex; gap: 5px; margin-left: auto">
        <button
          v-for="r in [0.75, 1, 1.25]"
          :key="r"
          class="btn ghost sm"
          :class="{ on: playbackRate === r }"
          @click="setRate(r)"
        >
          {{ r }}x
        </button>
      </div>
      <button class="btn ghost sm" :class="{ on: showTranscript }" @click="showTranscript = !showTranscript">
        {{ showTranscript ? 'Ẩn chữ Nhật' : 'Hiện chữ Nhật' }}
      </button>
    </div>

    <div
      v-if="showTranscript"
      class="ly"
      style="margin-top: 12px; margin-bottom: 4px"
    >
      <div class="ja" style="font-size: 22px; font-weight: 600">{{ current.vd }}</div>
      <div style="font-size: 13.5px; color: var(--ink-3); margin-top: 4px">
        Từ chính: <b class="ja">{{ current.t }}</b> ({{ current.r }}) — {{ current.v }}
      </div>
    </div>

    <div class="opts">
      <button
        v-for="(x, j) in options"
        :key="j"
        class="opt"
        :class="{
          locked: !!feedback,
          right: !!feedback && khoa(x) === khoa(current),
          wrong: !!feedback && pickedIdx === j && khoa(x) !== khoa(current)
        }"
        @click="choose(j)"
      >
        <span class="k">{{ j + 1 }}</span>
        <span>{{ x.vdv || x.v }}</span>
      </button>
    </div>

    <div v-if="feedback" class="fb" :class="feedback.ok ? 'right' : 'wrong'">
      <b>{{ feedback.ok ? 'Chính xác!' : 'Chưa đúng.' }}</b>
      <span class="sol">
        <span class="ja">{{ feedback.item.vd }}</span>
      </span>
      <div style="margin-top: 4px; color: var(--ink-2)">
        {{ feedback.item.vdv }} · Từ khoá: <b class="ja">{{ feedback.item.t }}</b> ({{ feedback.item.r }} — {{ feedback.item.v }})
      </div>
      <div class="row2">
        <button class="btn sm" @click="goNext">Câu tiếp theo →</button>
        <button class="btn ghost sm" @click="phat(feedback.item, true)">🔊 Nghe lại câu</button>
      </div>
    </div>
  </div>
</template>
