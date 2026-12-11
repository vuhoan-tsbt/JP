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
const { phat, thoiPhat } = useAudio()
const { bao, setFooter } = useUi()

const ds = ref([])
const i = ref(0)
const diem = ref(0)
const sai = ref([])
const inputVal = ref('')
const feedback = ref(null) // { ok: bool, item }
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
  feedback.value = null
  inputVal.value = ''
  if (i.value >= ds.value.length) {
    emit('progress', { done: ds.value.length, total: ds.value.length })
    return
  }
  emit('progress', { done: i.value, total: ds.value.length })
  nextTick(() => inputRef.value?.focus())
}

function submit(skip = false) {
  if (feedback.value || !current.value) return
  if (!skip && !inputVal.value.trim()) return
  const m = current.value
  const ok = !skip && dungRomaji(inputVal.value, m.r)
  feedback.value = { ok, item: m }
  phat(m, false)
  if (ok) {
    diem.value++
    datMuc(m, Math.max(mucDo(m), 1))
    autoTimer = setTimeout(() => {
      i.value++
      ask()
    }, 800)
  } else {
    sai.value.push(m)
    datMuc(m, 0)
    nextTick(() => nextBtnRef.value?.focus())
  }
}

function overrideRight() {
  if (!current.value) return
  diem.value++
  sai.value.pop()
  datMuc(current.value, Math.max(mucDo(current.value), 1))
  bao('Đã tính là đúng.')
  i.value++
  ask()
}

function goNext() {
  i.value++
  ask()
}

function onKey(e) {
  if (feedback.value && !feedback.value.ok && e.key === 'Enter') {
    e.preventDefault()
    goNext()
  }
}

onMounted(() => {
  setFooter('Gõ xong bấm Enter. Gõ si hay shi, ou hay o đều được tính đúng.')
  window.addEventListener('keydown', onKey)
  start()
})

onUnmounted(() => {
  clearTimeout(autoTimer)
  thoiPhat()
  window.removeEventListener('keydown', onKey)
})
</script>

<template>
  <div v-if="done">
    <ResultCard
      :tieu-de="diem === ds.length ? 'Gõ đúng hết' : 'Xong phần viết'"
      :diem="diem"
      :tong="ds.length"
      :loi="diem / ds.length >= 0.9 ? 'Nhớ cách đọc rất chắc.' : 'Xem lại mấy mục bên dưới rồi làm lại một lượt.'"
      :sai="sai"
      @again="start"
      @back="$emit('back')"
    />
  </div>

  <div v-else-if="current" class="qbox">
    <div class="ask">Nghĩa này đọc thế nào?</div>
    <div class="qvi">{{ current.v }}</div>
    <div v-if="current.p" style="color: var(--ink-3); font-size: 13.5px; margin-top: 4px">
      {{ current.p }}
    </div>

    <div class="answer">
      <input
        ref="inputRef"
        v-model="inputVal"
        :disabled="!!feedback"
        :class="{ right: feedback?.ok === true, wrong: feedback?.ok === false }"
        placeholder="gõ romaji…"
        autocomplete="off"
        autocapitalize="off"
        spellcheck="false"
        @keydown.enter="submit(false)"
      />
      <button class="btn" :disabled="!!feedback" @click="submit(false)">Trả lời</button>
      <button class="btn ghost" :disabled="!!feedback" @click="submit(true)">Chưa biết</button>
    </div>

    <div v-if="feedback" class="fb" :class="feedback.ok ? 'right' : 'wrong'">
      <template v-if="feedback.ok">
        <b>Đúng.</b> <span class="ja">{{ feedback.item.t }}</span> {{ feedback.item.r }}
      </template>
      <template v-else>
        <b>Đáp án</b>
        <span class="sol">
          <span class="ja">{{ feedback.item.t }}</span> — {{ feedback.item.r }}
        </span>
        <span class="row2">
          <button ref="nextBtnRef" class="btn sm" @click="goNext">Mục tiếp</button>
          <button class="btn ghost sm" @click="phat(feedback.item, false)">🔊 Nghe</button>
          <button class="btn ghost sm" @click="overrideRight">Tôi gõ đúng rồi</button>
        </span>
      </template>
    </div>
  </div>
</template>
