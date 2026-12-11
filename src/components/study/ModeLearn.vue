<script setup>
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue'
import { khoa, tron, dungRomaji } from '@/utils/text'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import { useUi } from '@/composables/useUi'
import ResultCard from '@/components/ResultCard.vue'

const props = defineProps({
  items: { type: Array, required: true },
  bai: { type: Object, default: null }
})

const emit = defineEmits(['progress', 'back'])

const { mucDo, datMuc, tienDo } = useProgress()
const { phat, thoiPhat } = useAudio()
const { setFooter } = useUi()

const CHUNG = 7
const hang = ref([])
const soCau = ref(0)
const phase = ref('ask') // 'ask' | 'round' | 'done'
const kieu = ref('chon') // 'chon' | 'go'
const chieu = ref('jv') // 'jv' | 'vj'
const options = ref([])
const pickedIdx = ref(null)
const inputVal = ref('')
const feedback = ref(null) // { ok: bool, item }
const inputRef = ref(null)
const nextBtnRef = ref(null)
let autoTimer = null

const laNguPhap = computed(() => props.bai?.phan === 'nguphap')
const current = computed(() => hang.value[0] || null)
const remainingCount = computed(() => props.items.filter(m => mucDo(m) < 2).length)

function updateProgress() {
  const td = tienDo(props.items)
  emit('progress', { done: td.thuoc, total: td.tong })
}

function startRound() {
  const con = props.items.filter(m => mucDo(m) < 2)
  if (!con.length) {
    phase.value = 'done'
    emit('progress', { done: props.items.length, total: props.items.length })
    return
  }
  hang.value = tron(con).slice(0, CHUNG)
  soCau.value = 0
  phase.value = 'ask'
  prepareQuestion()
}

function prepareQuestion() {
  clearTimeout(autoTimer)
  feedback.value = null
  pickedIdx.value = null
  inputVal.value = ''

  if (!hang.value.length) {
    updateProgress()
    if (remainingCount.value > 0) {
      phase.value = 'round'
    } else {
      phase.value = 'done'
    }
    return
  }

  updateProgress()
  const m = hang.value[0]
  const isGrammarItem = laNguPhap.value || m._phan === 'nguphap' || !!m.cauhoi
  kieu.value = mucDo(m) === 0 || isGrammarItem ? 'chon' : 'go'
  chieu.value = soCau.value % 2 === 0 ? 'jv' : 'vj'
  soCau.value++

  if (kieu.value === 'chon') {
    const khac = tron(
      props.items.filter(x => khoa(x) !== khoa(m) && x.v !== m.v && x.t !== m.t)
    ).slice(0, 3)
    options.value = tron([m, ...khac])
    if (chieu.value === 'jv') phat(m, false)
  } else {
    phat(m, false)
    nextTick(() => inputRef.value?.focus())
  }
}

function chooseOption(idx) {
  if (feedback.value || !current.value) return
  pickedIdx.value = idx
  const isRight = khoa(options.value[idx]) === khoa(current.value)
  handleAnswer(isRight)
}

function submitTyping() {
  if (feedback.value || !current.value || !inputVal.value.trim()) return
  const isRight = dungRomaji(inputVal.value, current.value.r)
  handleAnswer(isRight)
}

function handleAnswer(isRight) {
  const m = hang.value.shift()
  if (isRight) {
    datMuc(m, mucDo(m) + 1)
    phat(m, false)
    feedback.value = { ok: true, item: m }
    updateProgress()
    autoTimer = setTimeout(() => {
      prepareQuestion()
    }, 850)
  } else {
    datMuc(m, 0)
    hang.value.splice(Math.min(2, hang.value.length), 0, m)
    feedback.value = { ok: false, item: m }
    updateProgress()
    nextTick(() => nextBtnRef.value?.focus())
  }
}

function restartAll() {
  for (const m of props.items) datMuc(m, 0)
  startRound()
}

function onKey(e) {
  if (phase.value !== 'ask') return
  if (feedback.value && !feedback.value.ok && e.key === 'Enter') {
    e.preventDefault()
    prepareQuestion()
    return
  }
  if (kieu.value === 'chon' && !feedback.value) {
    const n = Number(e.key)
    if (n >= 1 && n <= options.value.length) {
      chooseOption(n - 1)
    }
  }
}

onMounted(() => {
  setFooter('Đúng hai lần liên tiếp thì mục đó tính là đã thuộc. Phím 1–4 để chọn nhanh.')
  window.addEventListener('keydown', onKey)
  startRound()
})

onUnmounted(() => {
  clearTimeout(autoTimer)
  thoiPhat()
  window.removeEventListener('keydown', onKey)
})
</script>

<template>
  <div v-if="phase === 'done'">
    <ResultCard
      tieu-de="Thuộc hết cả bài"
      :diem="props.items.length"
      :tong="props.items.length"
      loi="Không còn mục nào ở mức chưa thuộc. Làm thử phần Kiểm tra cho chắc."
      @again="restartAll"
      @back="$emit('back')"
    />
  </div>

  <div v-else-if="phase === 'round'" class="result">
    <div class="big">
      {{ tienDo(props.items).thuoc }}<small>/{{ props.items.length }}</small>
    </div>
    <h3>Xong một chặng</h3>
    <p>Còn {{ remainingCount }} mục nữa, mỗi chặng {{ CHUNG }} mục.</p>
    <div class="acts">
      <button class="btn" @click="startRound">Học chặng tiếp theo</button>
      <button class="btn ghost" @click="$emit('back')">Về bài</button>
    </div>
  </div>

  <div v-else-if="current" class="qbox">
    <template v-if="kieu === 'chon'">
      <div class="ask">
        {{
          chieu === 'jv'
            ? current.cauhoi
              ? 'Điền mẫu câu đúng vào chỗ trống'
              : 'Chữ này đọc và nghĩa là gì?'
            : current.cauhoi
              ? 'Ý này dùng mẫu câu nào?'
              : 'Nghĩa này là chữ nào?'
        }}
      </div>
      <div v-if="chieu === 'jv'" :class="current.cauhoi ? 'qvi ja' : 'qja'">
        {{ current.cauhoi || current.t }}
      </div>
      <div v-else class="qvi">{{ current.v }}</div>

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
          @click="chooseOption(j)"
        >
          <span class="k">{{ j + 1 }}</span>
          <span v-if="chieu === 'jv' && !current.cauhoi">{{ x.r }} — {{ x.v }}</span>
          <span v-else class="ja">{{ x.t }}</span>
        </button>
      </div>
    </template>

    <template v-else>
      <div class="ask">Gõ cách đọc bằng romaji</div>
      <div class="qja">{{ current.t }}</div>
      <div class="sub" style="color: var(--ink-3); font-size: 14px">{{ current.v }}</div>
      <div class="answer">
        <input
          ref="inputRef"
          v-model="inputVal"
          :disabled="!!feedback"
          :class="{ right: feedback?.ok === true, wrong: feedback?.ok === false }"
          placeholder="vd: konnichiwa"
          autocomplete="off"
          autocapitalize="off"
          spellcheck="false"
          @keydown.enter="submitTyping"
        />
        <button class="btn" :disabled="!!feedback" @click="submitTyping">Trả lời</button>
      </div>
    </template>

    <div v-if="feedback" class="fb" :class="feedback.ok ? 'right' : 'wrong'">
      <template v-if="feedback.ok">
        <b>Đúng.</b>
        <span class="ja"> {{ feedback.item.t }}</span> — {{ feedback.item.r }} — {{ feedback.item.v }}
      </template>
      <template v-else>
        <b>Chưa đúng.</b>
        <span class="sol">
          <span class="ja">{{ feedback.item.t }}</span> — {{ feedback.item.r }} — {{ feedback.item.v }}
        </span>
        <span class="row2">
          <button ref="nextBtnRef" class="btn sm" @click="prepareQuestion">Tiếp tục</button>
          <button class="btn ghost sm" @click="phat(feedback.item, false)">🔊 Nghe lại</button>
        </span>
      </template>
    </div>
  </div>
</template>
