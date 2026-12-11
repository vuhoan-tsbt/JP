<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { CACH } from '@/utils/constants'
import { tron } from '@/utils/text'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import ModeFlashcard from '@/components/study/ModeFlashcard.vue'
import ModeLearn from '@/components/study/ModeLearn.vue'
import ModeWrite from '@/components/study/ModeWrite.vue'
import ModeListen from '@/components/study/ModeListen.vue'
import ModeMatch from '@/components/study/ModeMatch.vue'
import ModeTest from '@/components/study/ModeTest.vue'
import ModeListeningLab from '@/components/study/ModeListeningLab.vue'

const route = useRoute()
const router = useRouter()
const { timBai, uniqueItems } = useData()
const { mucDo, coSao } = useProgress()
const { napAm, thoiPhat } = useAudio()

const progressDone = ref(0)
const progressTotal = ref(0)

const isCustom = computed(() => route.name === 'custom-study')
const modeId = computed(() => route.params.modeId)
const modeMeta = computed(() => CACH.find(c => c.id === modeId.value) || { id: modeId.value, t: modeId.value })
const bai = computed(() => (!isCustom.value ? timBai(route.params.lessonId) : null))

// Nếu học từ tab Ôn tập / Yêu thích, dựng tập mục theo query filter
const customItems = ref([])

function buildCustomItems() {
  if (!isCustom.value) {
    customItems.value = []
    return
  }
  const source = route.query.source || 'review'
  const filter = route.query.filter || (source === 'favorites' ? 'starred' : 'learning')
  const cap = route.query.cap || 'ALL'
  const phan = route.query.phan || 'ALL'

  let pool = uniqueItems.filter(m => {
    if (cap !== 'ALL' && m._cap !== cap) return false
    if (phan !== 'ALL' && m._phan !== phan) return false
    return true
  })

  if (filter === 'starred') {
    pool = pool.filter(m => coSao(m))
  } else if (filter === 'learning') {
    pool = pool.filter(m => mucDo(m) === 1)
  } else if (filter === 'mixed') {
    pool = pool.filter(m => mucDo(m) === 1 || coSao(m))
  } else if (filter === 'random') {
    pool = tron(pool.filter(m => mucDo(m) < 2)).slice(0, 30)
  }

  // Nếu chọn chế độ gõ romaji / nghe chép, bỏ các mẫu ngữ pháp không hợp gõ romaji
  if (modeId.value === 'viet' || modeId.value === 'nghe') {
    const nonGrammar = pool.filter(m => m._phan !== 'nguphap')
    if (nonGrammar.length) pool = nonGrammar
  }
  customItems.value = pool.slice(0, 60)
}

watch(
  [() => route.fullPath],
  () => {
    thoiPhat()
    progressDone.value = 0
    progressTotal.value = 0
    if (bai.value?.mp3) napAm(bai.value.mp3)
    buildCustomItems()
  },
  { immediate: true }
)

onUnmounted(() => thoiPhat())

const studyItems = computed(() => (isCustom.value ? customItems.value : bai.value?.items || []))

const headerTitle = computed(() => {
  if (!isCustom.value && bai.value) {
    return `${modeMeta.value.t} — ${bai.value.title}`
  }
  const label = route.query.source === 'favorites' ? 'Danh sách yêu thích ★' : 'Phiên ôn tập'
  return `${modeMeta.value.t} — ${label}`
})

const progressPercent = computed(() =>
  progressTotal.value ? `${(progressDone.value / progressTotal.value) * 100}%` : '0%'
)

const activeComponent = computed(() => {
  switch (modeId.value) {
    case 'the':
      return ModeFlashcard
    case 'hoc':
      return ModeLearn
    case 'viet':
      return ModeWrite
    case 'nghe':
      return ModeListen
    case 'ghep':
      return ModeMatch
    case 'kt':
      return ModeTest
    case 'nghe-hieu':
      return ModeListeningLab
    default:
      return ModeFlashcard
  }
})

function onProgress({ done, total }) {
  progressDone.value = done
  progressTotal.value = total
}

function goBack() {
  if (isCustom.value) {
    const target = route.query.source === 'favorites' ? 'favorites' : 'review'
    router.push({ name: target })
  } else if (bai.value) {
    router.push({ name: 'lesson', params: { lessonId: bai.value.id } })
  } else {
    router.push({ name: 'level', params: { cap: 'N5' } })
  }
}
</script>

<template>
  <div v-if="studyItems.length">
    <div class="sbar">
      <h2>{{ headerTitle }}</h2>
      <div class="count">{{ progressDone }} / {{ progressTotal }}</div>
    </div>
    <div class="prog">
      <i :style="{ width: progressPercent }"></i>
    </div>

    <component
      :is="activeComponent"
      :key="route.fullPath"
      :items="studyItems"
      :bai="bai"
      @progress="onProgress"
      @back="goBack"
    />
  </div>

  <div v-else class="empty-box">
    <div class="em-ic">📭</div>
    <h3>Chưa có mục nào để luyện</h3>
    <p>Danh sách hiện đang trống hoặc chưa có mục phù hợp với chế độ học này.</p>
    <button class="btn" @click="goBack">Quay lại</button>
  </div>
</template>
