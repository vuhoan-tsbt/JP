<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { PHAN } from '@/utils/constants'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useUi } from '@/composables/useUi'
import ProgressBar from '@/components/ProgressBar.vue'

const route = useRoute()
const router = useRouter()
const { baiCua } = useData()
const { tienDo } = useProgress()
const { setFooter } = useUi()

const cap = computed(() => route.params.cap)
const phanId = computed(() => route.params.phan)
const phan = computed(() => PHAN.find(p => p.id === phanId.value) || { id: phanId.value, t: phanId.value, d: '' })
const lessons = computed(() => baiCua(cap.value, phanId.value))
const totalItems = computed(() => lessons.value.reduce((acc, b) => acc + b.items.length, 0))

function openLesson(bai) {
  router.push({ name: 'lesson', params: { lessonId: bai.id } })
}

onMounted(() => {
  setFooter(
    phanId.value === 'nghe'
      ? 'Mỗi bài luyện nghe gồm các câu tiếng Nhật thu sẵn. Nghe ở tốc độ 0.75x nếu cần nghe kỹ từng âm.'
      : 'Mỗi bài có nhiều cách học. Làm hết một bài rồi hãy sang bài sau.'
  )
})
</script>

<template>
  <div>
    <div class="hero" style="padding-bottom: 12px">
      <h1>{{ phan.t }} · {{ cap }}</h1>
      <p>{{ phan.d }} Hiện có {{ lessons.length }} bài, tổng {{ totalItems }} mục.</p>

      <div v-if="phanId === 'kana'" style="margin-top: 14px">
        <router-link :to="{ name: 'kana-chart' }" class="btn sm">
          あ Mở bảng chữ 50 âm trực quan
        </router-link>
      </div>
    </div>

    <div class="bais">
      <button
        v-for="(b, idx) in lessons"
        :key="b.id"
        class="bai"
        @click="openLesson(b)"
      >
        <span class="no">BÀI {{ String(idx + 1).padStart(2, '0') }}</span>
        <h4>{{ b.title }}</h4>
        <span class="xem ja">
          {{ b.items.slice(0, 7).map(m => m.t).join(' ') }}
        </span>
        <span class="d">
          {{ b.items.length }} mục{{ b.dur ? ` · ${Math.round(b.dur)} giây tiếng` : '' }}
        </span>
        <ProgressBar
          :thuoc="tienDo(b.items).thuoc"
          :hoc="tienDo(b.items).hoc"
          :tong="b.items.length"
        />
        <span class="legend">
          <span><span class="dot ok"></span>{{ tienDo(b.items).thuoc }} thuộc</span>
          <span><span class="dot go"></span>{{ tienDo(b.items).hoc }} đang học</span>
          <span><span class="dot no"></span>{{ tienDo(b.items).chua }} chưa</span>
        </span>
      </button>
    </div>
  </div>
</template>
