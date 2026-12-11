<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { khoa, tron } from '@/utils/text'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import { useUi } from '@/composables/useUi'
import ResultCard from '@/components/ResultCard.vue'

const props = defineProps({
  items: { type: Array, required: true },
  bai: { type: Object, default: null }
})

const emit = defineEmits(['progress', 'back'])

const { datMuc, coSao, doiSao } = useProgress()
const { phat, thoiPhat, isPlaying } = useAudio()
const { setFooter } = useUi()

const sourceItems = ref([])
const ds = ref([])
const i = ref(0)
const lat = ref(false)
const xao = ref(false)
const tuDoc = ref(true)
const chay = ref(false)
const biet = ref(new Set())
const chua = ref(new Set())
let timer = null

const done = computed(() => ds.value.length > 0 && i.value >= ds.value.length)
const current = computed(() => (!done.value ? ds.value[i.value] : null))
const missedItems = computed(() =>
  sourceItems.value.filter(m => chua.value.has(khoa(m)))
)

function init(list) {
  stopAuto()
  sourceItems.value = list.slice()
  ds.value = xao.value ? tron(list) : list.slice()
  i.value = 0
  lat.value = false
  biet.value = new Set()
  chua.value = new Set()
  emit('progress', { done: 0, total: ds.value.length })
  if (tuDoc.value && ds.value[0]) {
    phat(ds.value[0], false)
  }
}

watch(
  () => props.items,
  val => init(val),
  { immediate: true }
)

watch([i, done], () => {
  if (done.value) {
    stopAuto()
    emit('progress', { done: ds.value.length, total: ds.value.length })
  } else {
    emit('progress', { done: i.value, total: ds.value.length })
  }
})

function stopAuto() {
  chay.value = false
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

function toggleAuto() {
  if (chay.value) {
    stopAuto()
  } else {
    chay.value = true
    timer = setInterval(() => {
      if (done.value) {
        stopAuto()
        return
      }
      if (!lat.value) {
        lat.value = true
      } else {
        nextCard(false)
      }
    }, 2600)
  }
}

function flip() {
  lat.value = !lat.value
}

function prevCard() {
  stopAuto()
  if (i.value > 0) {
    i.value--
    lat.value = false
    if (tuDoc.value && current.value) phat(current.value, false)
  }
}

function nextCard(manual = true) {
  if (manual) stopAuto()
  i.value++
  lat.value = false
  if (tuDoc.value && current.value) phat(current.value, false)
}

function markNo() {
  if (!current.value) return
  stopAuto()
  const k = khoa(current.value)
  chua.value.add(k)
  biet.value.delete(k)
  datMuc(current.value, 0)
  nextCard(false)
}

function markYes() {
  if (!current.value) return
  stopAuto()
  const k = khoa(current.value)
  biet.value.add(k)
  chua.value.delete(k)
  datMuc(current.value, 2)
  nextCard(false)
}

function toggleShuffle() {
  stopAuto()
  xao.value = !xao.value
  ds.value = xao.value ? tron(sourceItems.value) : sourceItems.value.slice()
  i.value = 0
  lat.value = false
  if (tuDoc.value && current.value) phat(current.value, false)
}

function onKey(e) {
  if (done.value) return
  if (e.target && ['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return
  if (e.key === ' ') {
    e.preventDefault()
    flip()
  } else if (e.key === 'ArrowRight') {
    nextCard(true)
  } else if (e.key === 'ArrowLeft') {
    prevCard()
  } else if (e.key.toLowerCase() === 's' && current.value) {
    phat(current.value, false)
  }
}

onMounted(() => {
  setFooter('Phím cách để lật, mũi tên trái phải để chuyển thẻ, phím S để nghe lại.')
  window.addEventListener('keydown', onKey)
})

onUnmounted(() => {
  stopAuto()
  thoiPhat()
  window.removeEventListener('keydown', onKey)
})
</script>

<template>
  <div v-if="done">
    <ResultCard
      tieu-de="Hết bộ thẻ"
      :diem="biet.size"
      :tong="ds.length"
      :loi="missedItems.length ? 'Những mục dưới đây được đánh dấu là chưa thuộc.' : 'Cả bài đều đã đánh dấu thuộc.'"
      :sai="missedItems"
      @again="init(props.items)"
      @back="$emit('back')"
    >
      <template v-if="missedItems.length" #extra>
        <div style="display: flex; justify-content: center; margin-top: 13px">
          <button class="btn" @click="init(missedItems)">
            Lật riêng {{ missedItems.length }} mục chưa thuộc
          </button>
        </div>
      </template>
    </ResultCard>
  </div>

  <div v-else-if="current">
    <div class="card tap" @click="flip">
      <button
        class="mini tl"
        :class="{ on: coSao(current) }"
        title="Đánh dấu sao"
        @click.stop="doiSao(current)"
      >
        ★
      </button>
      <span class="tr">
        <button
          class="mini speak"
          :class="{ on: isPlaying(current, false) }"
          title="Nghe"
          @click.stop="phat(current, false)"
        >
          🔊
        </button>
      </span>

      <template v-if="lat">
        <div class="romaji">{{ current.r }}</div>
        <div class="mean">{{ current.v }}</div>
        <div v-if="current.on || current.kun" class="sub">
          <span class="ja">{{ current.on || '–' }}</span>
          &nbsp;·&nbsp;
          <span class="ja">{{ current.kun || '–' }}</span>
        </div>
        <div v-else-if="current.d && current.d !== current.t" class="sub ja">
          {{ current.d }}
        </div>
        <div v-if="current.vd" class="vd">
          <b class="ja">{{ current.vd }}</b>
          {{ current.vdv || '' }}
        </div>
      </template>

      <template v-else>
        <div :class="(current.t || '').length <= 3 ? 'big-ja' : 'mid-ja'">
          {{ current.t }}
        </div>
        <span v-if="current.p" class="pos">{{ current.p }}</span>
      </template>

      <div class="hint">
        {{ lat ? 'Bấm để xem lại mặt trước' : 'Bấm vào thẻ để xem cách đọc và nghĩa' }}
      </div>
    </div>

    <div class="pile">
      <button class="btn ghost" :disabled="i === 0" @click="prevCard">← Trước</button>
      <button class="btn ghost" @click="markNo">Chưa thuộc</button>
      <button class="btn" @click="markYes">Đã thuộc ✓</button>
      <button class="btn ghost" @click="nextCard(true)">Sau →</button>
    </div>

    <div class="pile">
      <button class="btn ghost sm" :class="{ on: chay }" @click="toggleAuto">
        {{ chay ? '⏸ Dừng tự chạy' : '▶ Tự chạy' }}
      </button>
      <button class="btn ghost sm" :class="{ on: xao }" @click="toggleShuffle">
        🔀 Xáo thứ tự
      </button>
      <button class="btn ghost sm" :class="{ on: tuDoc }" @click="tuDoc = !tuDoc">
        🔊 Tự đọc
      </button>
      <button v-if="current.vd" class="btn ghost sm" @click="phat(current, true)">
        例 Nghe ví dụ
      </button>
      <button class="btn ghost sm" @click="init(sourceItems)">Bắt đầu lại</button>
    </div>
  </div>
</template>
