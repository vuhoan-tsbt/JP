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

const { mucDo, datMuc, luuKT } = useProgress()
const { thoiPhat } = useAudio()
const { hoiLai, setFooter } = useUi()

const questions = ref([])
const answers = ref({})
const submitted = ref(false)
const score = ref(0)
const missed = ref([])
const resultRef = ref(null)

const laNguPhap = computed(() => props.bai?.phan === 'nguphap')

const answeredCount = computed(() =>
  Object.keys(answers.value).filter(k => String(answers.value[k] ?? '').trim() !== '').length
)

function updateProgress() {
  emit('progress', {
    done: submitted.value ? questions.value.length : answeredCount.value,
    total: questions.value.length
  })
}

function start() {
  submitted.value = false
  answers.value = {}
  score.value = 0
  missed.value = []

  const so = Math.min(20, props.items.length)
  const chosen = tron(props.items).slice(0, so)
  questions.value = chosen.map((m, i) => {
    const isGrammarItem = laNguPhap.value || m._phan === 'nguphap' || !!m.cauhoi
    const k = isGrammarItem ? i % 2 : i % 3
    if (k === 0) {
      const khac = tron(props.items.filter(x => khoa(x) !== khoa(m) && x.v !== m.v)).slice(0, 3)
      return { k: 'mc', m, bon: tron([m, ...khac]), ok: null, gt: '' }
    }
    if (k === 1) {
      const lech = Math.random() < 0.5 && props.items.length > 1
      const otherPool = props.items.filter(x => x.v !== m.v)
      const gia = lech && otherPool.length ? tron(otherPool)[0] : m
      return { k: 'tf', m, gia, that: gia === m, ok: null, gt: '' }
    }
    return { k: 'wr', m, ok: null, gt: '' }
  })
  updateProgress()
}

function pickMC(qIdx, optIdx) {
  if (submitted.value) return
  answers.value[qIdx] = optIdx
  updateProgress()
}

function pickTF(qIdx, val) {
  if (submitted.value) return
  answers.value[qIdx] = val
  updateProgress()
}

function onInput(qIdx, val) {
  answers.value[qIdx] = val
  updateProgress()
}

function requestSubmit() {
  const thieu = questions.value.length - answeredCount.value
  if (thieu > 0) {
    hoiLai(
      `Còn ${thieu} câu chưa làm`,
      'Nộp luôn thì những câu đó tính là sai.',
      'Nộp bài',
      grade
    )
  } else {
    grade()
  }
}

function grade() {
  let diem = 0
  const saiList = []
  questions.value.forEach((q, i) => {
    let ok = false
    let gt = ''
    if (q.k === 'mc') {
      const j = answers.value[i]
      ok = j !== undefined && khoa(q.bon[j]) === khoa(q.m)
      gt = `${q.m.t} (${q.m.r}) = ${q.m.v}`
    } else if (q.k === 'tf') {
      ok = answers.value[i] !== undefined && Boolean(answers.value[i]) === q.that
      gt = q.that
        ? 'Cặp này ghép đúng.'
        : `${q.m.t} nghĩa là ${q.m.v}, không phải ${q.gia.v}.`
    } else {
      ok = dungRomaji(answers.value[i] || '', q.m.r)
      gt = `Đáp án: ${q.m.r} — ${q.m.v}`
    }
    q.ok = ok
    q.gt = gt
    if (ok) {
      diem++
      datMuc(q.m, Math.max(mucDo(q.m), 1))
    } else {
      saiList.push(q.m)
      datMuc(q.m, 0)
    }
  })

  score.value = diem
  missed.value = saiList
  submitted.value = true
  if (props.bai) {
    luuKT(props.bai.id, diem, questions.value.length)
  }
  updateProgress()
  nextTick(() => {
    resultRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  })
}

const summaryTitle = computed(() => {
  const ratio = questions.value.length ? score.value / questions.value.length : 0
  if (score.value === questions.value.length) return 'Đúng hết'
  if (ratio >= 0.8) return 'Tốt'
  if (ratio >= 0.5) return 'Tạm được'
  return 'Cần ôn lại'
})

onMounted(() => {
  setFooter('Làm hết rồi bấm Nộp bài. Máy chấm một lượt và chỉ ra từng câu sai.')
  start()
})

onUnmounted(() => {
  thoiPhat()
})
</script>

<template>
  <div>
    <div
      v-for="(q, i) in questions"
      :key="i"
      class="qcard"
      :class="{ right: submitted && q.ok, wrong: submitted && !q.ok }"
    >
      <div class="qnum">
        <span>CÂU {{ String(i + 1).padStart(2, '0') }}</span>
        <span>{{ q.k === 'mc' ? 'Chọn nghĩa đúng' : q.k === 'tf' ? 'Đúng hay sai' : 'Gõ romaji' }}</span>
      </div>

      <template v-if="q.k === 'mc'">
        <div
          :class="q.m.cauhoi ? 'qvi ja' : 'qja'"
          :style="q.m.cauhoi ? undefined : { fontSize: 'clamp(28px, 6vw, 42px)' }"
        >
          {{ q.m.cauhoi || q.m.t }}
        </div>
        <div class="opts">
          <button
            v-for="(x, j) in q.bon"
            :key="j"
            class="opt"
            :class="{
              locked: submitted,
              selected: !submitted && answers[i] === j,
              right: submitted && khoa(x) === khoa(q.m),
              wrong: submitted && answers[i] === j && khoa(x) !== khoa(q.m)
            }"
            @click="pickMC(i, j)"
          >
            <span class="k">{{ 'ABCD'[j] }}</span>
            <span v-if="q.m.cauhoi" class="ja">{{ x.t }}</span>
            <span v-else>{{ x.v }}</span>
          </button>
        </div>
      </template>

      <template v-else-if="q.k === 'tf'">
        <div class="qvi">
          <span class="ja">{{ q.m.t }}</span> &nbsp;=&nbsp; {{ q.gia.v }}
        </div>
        <div class="tf">
          <button
            class="btn ghost"
            :class="{ on: submitted ? q.that : answers[i] === 1 }"
            :disabled="submitted"
            @click="pickTF(i, 1)"
          >
            Đúng
          </button>
          <button
            class="btn ghost"
            :class="{ on: submitted ? !q.that : answers[i] === 0 }"
            :disabled="submitted"
            @click="pickTF(i, 0)"
          >
            Sai
          </button>
        </div>
      </template>

      <template v-else>
        <div class="qja" style="font-size: clamp(28px, 6vw, 42px)">{{ q.m.t }}</div>
        <div class="answer">
          <input
            :value="answers[i] || ''"
            :disabled="submitted"
            :class="{ right: submitted && q.ok, wrong: submitted && !q.ok }"
            placeholder="gõ romaji…"
            autocomplete="off"
            autocapitalize="off"
            spellcheck="false"
            @input="onInput(i, $event.target.value)"
          />
        </div>
      </template>

      <div v-if="submitted" class="fb" :class="q.ok ? 'right' : 'wrong'">
        <b>{{ q.ok ? 'Đúng.' : 'Sai.' }}</b> {{ q.gt }}
      </div>
    </div>

    <div style="display: flex; gap: 10px; margin: 16px 0 10px; flex-wrap: wrap">
      <button class="btn" :disabled="submitted" @click="requestSubmit">
        {{ submitted ? `Đã chấm: ${score}/${questions.length}` : 'Nộp bài' }}
      </button>
      <button class="btn ghost" @click="$emit('back')">Về bài</button>
    </div>

    <div v-if="submitted" ref="resultRef" style="margin-top: 16px">
      <ResultCard
        :tieu-de="summaryTitle"
        :diem="score"
        :tong="questions.length"
        :loi="
          score / questions.length >= 0.8
            ? 'Bài này nắm chắc rồi.'
            : 'Cuộn lên xem từng câu sai, đã tô đỏ kèm đáp án.'
        "
        :sai="missed"
        again-label="Đề khác"
        @again="start"
        @back="$emit('back')"
      />
    </div>
  </div>
</template>
