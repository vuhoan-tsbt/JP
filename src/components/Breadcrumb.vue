<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { PHAN, CACH } from '@/utils/constants'
import { useData } from '@/composables/useData'

const route = useRoute()
const { timBai } = useData()

const crumbs = computed(() => {
  const list = []
  if (route.name === 'level') {
    list.push({ label: route.params.cap })
  } else if (route.name === 'section') {
    const cap = route.params.cap
    const p = PHAN.find(x => x.id === route.params.phan)
    list.push({ label: cap, to: { name: 'level', params: { cap } } })
    list.push({ label: p ? p.t : route.params.phan })
  } else if (route.name === 'lesson') {
    const bai = timBai(route.params.lessonId)
    if (bai) {
      const p = PHAN.find(x => x.id === bai.phan)
      list.push({ label: bai.cap, to: { name: 'level', params: { cap: bai.cap } } })
      list.push({ label: p ? p.t : bai.phan, to: { name: 'section', params: { cap: bai.cap, phan: bai.phan } } })
      list.push({ label: bai.title })
    }
  } else if (route.name === 'study') {
    const bai = timBai(route.params.lessonId)
    const mode = CACH.find(c => c.id === route.params.modeId)
    if (bai) {
      const p = PHAN.find(x => x.id === bai.phan)
      list.push({ label: bai.cap, to: { name: 'level', params: { cap: bai.cap } } })
      list.push({ label: p ? p.t : bai.phan, to: { name: 'section', params: { cap: bai.cap, phan: bai.phan } } })
      list.push({ label: bai.title, to: { name: 'lesson', params: { lessonId: bai.id } } })
      list.push({ label: mode ? mode.t : route.params.modeId })
    }
  } else if (route.name === 'kana-chart') {
    list.push({ label: 'N5', to: { name: 'level', params: { cap: 'N5' } } })
    list.push({ label: 'Bảng chữ Kana trực quan' })
  } else if (route.name === 'dictionary') {
    list.push({ label: 'Tra từ toàn bộ N5–N3' })
  } else if (route.name === 'review') {
    list.push({ label: 'Ôn tập thông minh' })
  } else if (route.name === 'favorites') {
    list.push({ label: 'Danh sách yêu thích ★' })
  } else if (route.name === 'stats') {
    list.push({ label: 'Thống kê & Tiến độ' })
  } else if (route.name === 'custom-study') {
    const source = route.query.source === 'favorites' ? 'favorites' : 'review'
    const mode = CACH.find(c => c.id === route.params.modeId)
    list.push({
      label: source === 'favorites' ? 'Yêu thích ★' : 'Ôn tập',
      to: { name: source }
    })
    list.push({ label: mode ? mode.t : route.params.modeId })
  }
  return list
})
</script>

<template>
  <nav v-if="crumbs.length" class="crumb" aria-label="Đường dẫn">
    <template v-for="(item, idx) in crumbs" :key="idx">
      <span v-if="idx > 0" class="sep">›</span>
      <router-link v-if="item.to" :to="item.to">{{ item.label }}</router-link>
      <span v-else>{{ item.label }}</span>
    </template>
  </nav>
</template>
