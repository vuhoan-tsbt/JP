<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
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

const { ST, mucDo, datMuc, luuGhep } = useProgress()
const { phat, thoiPhat } = useAudio()
const { setFooter } = useUi()

const tiles = ref([])
const totalPairs = ref(0)
const matchedPairs = ref(0)
const pickedIdx = ref(null)
const elapsed = ref(0)
const finished = ref(false)
const recordInfo = ref({ kl: false, cu: null })

let startTime = 0
let timer = null

const bestRecord = computed(() => (props.bai ? ST.ghep[props.bai.id] : null))

function start() {
  clearInterval(timer)
  timer = null
  startTime = 0
  elapsed.value = 0
  finished.value = false
  pickedIdx.value = null
  matchedPairs.value = 0

  const so = Math.min(6, props.items.length)
  totalPairs.value = so
  const chosen = tron(props.items).slice(0, so)
  tiles.value = tron([
    ...chosen.map(m => ({ m, mat: 'ja', status: 'idle' })),
    ...chosen.map(m => ({ m, mat: 'vi', status: 'idle' }))
  ])
  emit('progress', { done: 0, total: so })
}

function tap(idx) {
  const tile = tiles.value[idx]
  if (!tile || tile.status === 'gone' || tile.status === 'hit') return

  if (!startTime) {
    startTime = Date.now()
    timer = setInterval(() => {
      elapsed.value = (Date.now() - startTime) / 1000
    }, 100)
  }

  if (pickedIdx.value === null) {
    pickedIdx.value = idx
    tile.status = 'pick'
    return
  }

  if (pickedIdx.value === idx) {
    tile.status = 'idle'
    pickedIdx.value = null
    return
  }

  const prevIdx = pickedIdx.value
  const prev = tiles.value[prevIdx]
  pickedIdx.value = null

  if (khoa(prev.m) === khoa(tile.m) && prev.mat !== tile.mat) {
    prev.status = 'hit'
    tile.status = 'hit'
    phat(prev.m, false)
    matchedPairs.value++
    emit('progress', { done: matchedPairs.value, total: totalPairs.value })
    datMuc(prev.m, Math.max(mucDo(prev.m), 1))
    setTimeout(() => {
      prev.status = 'gone'
      tile.status = 'gone'
    }, 320)

    if (matchedPairs.value === totalPairs.value) {
      clearInterval(timer)
      const sec = (Date.now() - startTime) / 1000
      elapsed.value = sec
      if (props.bai) {
        recordInfo.value = luuGhep(props.bai.id, sec)
      } else {
        recordInfo.value = { kl: true, cu: null }
      }
      setTimeout(() => {
        finished.value = true
      }, 440)
    }
  } else {
    prev.status = 'miss'
    tile.status = 'miss'
    setTimeout(() => {
      if (prev.status === 'miss') prev.status = 'idle'
      if (tile.status === 'miss') tile.status = 'idle'
    }, 340)
  }
}

onMounted(() => {
  setFooter('Bấm một chữ rồi bấm nghĩa của nó. Ghép hết thì dừng giờ.')
  start()
})

onUnmounted(() => {
  clearInterval(timer)
  thoiPhat()
})
</script>

<template>
  <div v-if="finished">
    <ResultCard
      :tieu-de="recordInfo.kl ? 'Kỷ lục mới' : 'Xong rồi'"
      :diem="elapsed.toFixed(1)"
      unit=" giây"
      :loi="
        recordInfo.kl
          ? 'Nhanh hơn lần trước.'
          : `Kỷ lục là ${recordInfo.cu.toFixed(1)} giây, còn cách ${(elapsed - recordInfo.cu).toFixed(1)} giây.`
      "
      again-label="Ván khác"
      @again="start"
      @back="$emit('back')"
    />
  </div>

  <div v-else class="qbox">
    <div class="ask">
      Ghép {{ totalPairs }} cặp — <span class="mono">{{ elapsed.toFixed(1) }}</span> giây
      <template v-if="bestRecord">
        · kỷ lục <span class="mono">{{ bestRecord.toFixed(1) }}</span> giây
      </template>
    </div>

    <div class="grid-match">
      <button
        v-for="(tile, j) in tiles"
        :key="j"
        class="tile-m"
        :class="[tile.mat === 'ja' ? 'jp' : '', tile.status !== 'idle' ? tile.status : '']"
        @click="tap(j)"
      >
        {{ tile.mat === 'ja' ? tile.m.t : tile.m.v }}
      </button>
    </div>
  </div>
</template>
