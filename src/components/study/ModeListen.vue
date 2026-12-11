<script setup>
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue'
import { tron, dungRomaji } from '@/utils/text'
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
const lanSai = ref(0)
const sai = ref([])
const inputVal = ref('')
const hintText = ref('')
const state = ref('idle') // 'idle' | 'right' | 'retry' | 'fail'
const inputRef = ref(null)
const nextBtnRef = ref(null)
let autoTimer = null

const done = computed(() => ds.value.length > 0 && i.value >= ds.value.length)
const current = computed(() => (!done.value ? ds.value[i.value] : null))

function start() {
  clearTimeout(autoTimer)
  ds.value = tron(props.items)
  i.value = 0
  diem.value = 0
  sai.value = []
  ask()
}

function ask() {
  clearTimeout(autoTimer)
  lanSai.value = 0
  inputVal.value = ''
  hintText.value = ''
  state.value = 'idle'
  if (i.value >= ds.value.length) {
    emit('progress', { done: ds.value.length, total: ds.value.length })
    return
  }
  emit('progress', { done: i.value, total: ds.value.length })
  nextTick(() => {
    inputRef.value?.focus()
    if (current.value) phat(current.value, false)
  })
}

function showHint() {
  if (!current.value) return
  hintText.value = current.value.v + (current.value.p ? ` · ${current.value.p}` : '')
}

function submit() {
  if (!current.value || state.value === 'right' || state.value === 'fail') return
  if (!inputVal.value.trim()) return
  const m = current.value

  if (dungRomaji(inputVal.value, m.r)) {
    diem.value++
    lanSai.value = 0
    datMuc(m, Math.max(mucDo(m), 1))
    state.value = 'right'
    autoTimer = setTimeout(() => {
      i.value++
      ask()
    }, 800)
  } else if (lanSai.value === 0) {
    lanSai.value = 1
    state.value = 'retry'
    hintText.value = m.v
    autoTimer = setTimeout(() => {
      state.value = 'idle'
      inputVal.value = ''
      nextTick(() => inputRef.value?.focus())
      phat(m, false)
    }, 550)
  } else {
    lanSai.value = 0
    sai.value.push(m)
    datMuc(m, 0)
    state.value = 'fail'
    nextTick(() => nextBtnRef.value?.focus())
  }
}

function goNext() {
  i.value++
  ask()
}

onMounted(() => {
  setFooter('Nghe rồi gõ lại bằng romaji. Bấm nút nghe lại bao nhiêu lần cũng được.')
  start()
})

onUnmounted(() => {
  clearTimeout(autoTimer)
  thoiPhat()
})
</script>

<template>
  <div v-if="done">
    <ResultCard
      :tieu-de="diem === ds.length ? 'Nghe chép đúng hết' : 'Xong phần nghe chép'"
      :diem="diem"
      :tong="ds.length"
      loi="Nghe chép là cách nhanh nhất để quen âm. Mục nào sai thì nghe lại vài lần."
      :sai="sai"
      @again="start"
      @back="$emit('back')"
    />
  </div>

  <div v-else-if="current" class="qbox" style="text-align: center">
    <div class="ask">Nghe và gõ lại bằng romaji</div>

    <div style="margin: 16px 0 8px">
      <button
        class="btn"
        style="font-size: 20px; padding: 14px 26px"
        @click="phat(current, false)"
      >
        🔊 Nghe
      </button>
    </div>

    <div style="display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; margin-top: 10px">
      <button
        v-for="r in [0.75, 1, 1.25]"
        :key="r"
        class="btn ghost sm"
        :class="{ on: playbackRate === r }"
        @click="setRate(r)"
      >
        {{ r }}x
      </button>
      <button class="btn ghost sm" @click="showHint">Gợi ý nghĩa</button>
      <button v-if="current.vd" class="btn ghost sm" @click="phat(current, true)">
        例 Nghe ví dụ
      </button>
    </div>

    <div style="color: var(--ink-3); font-size: 14.5px; margin-top: 10px; min-height: 22px">
      {{ hintText }}
    </div>

    <div class="answer" style="justify-content: center">
      <input
        ref="inputRef"
        v-model="inputVal"
        :disabled="state === 'right' || state === 'fail'"
        :class="{ right: state === 'right', wrong: state === 'retry' || state === 'fail' }"
        placeholder="gõ romaji…"
        autocomplete="off"
        autocapitalize="off"
        spellcheck="false"
        @keydown.enter="submit"
      />
      <button class="btn" :disabled="state === 'right' || state === 'fail'" @click="submit">
        Trả lời
      </button>
    </div>

    <div v-if="state === 'right'" class="fb right">
      <b>Đúng.</b> <span class="ja">{{ current.t }}</span> — {{ current.v }}
    </div>
    <div v-else-if="state === 'retry'" class="fb wrong">
      <b>Chưa đúng.</b> Nghe lại lần nữa, đây là nghĩa của nó.
    </div>
    <div v-else-if="state === 'fail'" class="fb wrong">
      <b>Đáp án</b>
      <span class="sol">
        <span class="ja">{{ current.t }}</span> — {{ current.r }} — {{ current.v }}
      </span>
      <span class="row2">
        <button ref="nextBtnRef" class="btn sm" @click="goNext">Mục tiếp</button>
      </span>
    </div>
  </div>
</template>
