<script setup>
import { computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { CAPS, PHAN, MUC_TIEU, GIOI_THIEU } from '@/utils/constants'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useUi } from '@/composables/useUi'
import ProgressBar from '@/components/ProgressBar.vue'

const route = useRoute()
const router = useRouter()
const { baiCua, mucCua, mucDon } = useData()
const { tienDo } = useProgress()
const { setFooter } = useUi()

const cap = computed(() => (CAPS.includes(route.params.cap) ? route.params.cap : 'N5'))

const sections = computed(() =>
  PHAN.filter(p => p.id !== 'kana' || baiCua(cap.value, 'kana').length > 0).map(p => {
    const bais = baiCua(cap.value, p.id)
    const ms = mucCua(cap.value, p.id)
    return {
      p,
      n: bais.length,
      td: tienDo(ms)
    }
  })
)

// Tổng mục đang có (trừ phần kiểm tra & luyện nghe để không đếm trùng mục gốc)
const coreItems = computed(() =>
  sections.value
    .filter(s => !['kiemtra', 'nghe'].includes(s.p.id))
    .reduce((acc, s) => acc.concat(mucCua(cap.value, s.p.id)), [])
)

const totalProgress = computed(() => tienDo(coreItems.value))

const jlptCoverage = computed(() =>
  ['tu', 'kanji', 'nguphap'].map(id => {
    const co = mucDon(cap.value, id)
    const can = (MUC_TIEU[cap.value] || {})[id] || 0
    const ten = PHAN.find(p => p.id === id)?.t || id
    return { id, ten, co, can, ok: co >= can }
  })
)

function openSection(phanId) {
  router.push({ name: 'section', params: { cap: cap.value, phan: phanId } })
}

const updateFoot = () =>
  setFooter(
    'Tiến độ lưu trong trình duyệt của máy này. Phát âm là giọng Nhật thu sẵn trong file, không cần mạng.'
  )

onMounted(updateFoot)
watch(cap, updateFoot)
</script>

<template>
  <div>
    <div class="hero">
      <h1>Trình độ {{ cap }}</h1>
      <p>{{ GIOI_THIEU[cap] }}</p>
      <div class="tiles">
        <div class="tile">
          <div class="n">{{ totalProgress.tong }}</div>
          <div class="l">mục đang có</div>
        </div>
        <div class="tile ok">
          <div class="n">{{ totalProgress.thuoc }}</div>
          <div class="l">đã thuộc</div>
        </div>
        <div class="tile go">
          <div class="n">{{ totalProgress.hoc }}</div>
          <div class="l">đang học</div>
        </div>
        <div class="tile ac">
          <div class="n">{{ sections.filter(x => x.n > 0).length }}/{{ sections.length }}</div>
          <div class="l">phần đã có bài</div>
        </div>
      </div>
    </div>

    <div class="phans">
      <button
        v-for="s in sections"
        :key="s.p.id"
        class="phan"
        :disabled="!s.n"
        @click="openSection(s.p.id)"
      >
        <div style="display: flex; align-items: center; justify-content: space-between; width: 100%">
          <span class="k ja">{{ s.p.k }}</span>
          <span v-if="s.p.id === 'nghe'" class="pill-tag">Mới</span>
        </div>
        <h3>{{ s.p.t }}</h3>
        <span class="d">{{ s.p.d }}</span>

        <template v-if="s.n">
          <ProgressBar :thuoc="s.td.thuoc" :hoc="s.td.hoc" :tong="s.td.tong" />
          <span class="legend">
            <span>{{ s.n }} bài · {{ s.td.tong }} mục</span>
            <span><span class="dot ok"></span>{{ s.td.thuoc }}</span>
            <span><span class="dot go"></span>{{ s.td.hoc }}</span>
          </span>
        </template>
        <span v-else class="soon">đang xây</span>
      </button>
    </div>

    <div class="note">
      <b>Thứ tự nên học:</b>
      {{ cap === 'N5' ? 'Bảng chữ → ' : '' }}Từ vựng → Kanji → Ngữ pháp → Luyện nghe, xong mỗi phần thì làm Kiểm tra.
      <br />
      <b>So với danh sách chuẩn {{ cap }} (đếm dồn cả các cấp dưới, theo cách JLPT tính):</b>
      <template v-for="(item, idx) in jlptCoverage" :key="item.id">
        <span v-if="idx > 0"> · </span>
        {{ item.ten }} {{ item.co }}/{{ item.can }}{{ item.ok ? ' ✓' : '' }}
      </template>.
    </div>
  </div>
</template>
