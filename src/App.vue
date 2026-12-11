<script setup>
import { onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useData } from '@/composables/useData'
import { useUi } from '@/composables/useUi'
import TopNav from '@/components/TopNav.vue'
import Breadcrumb from '@/components/Breadcrumb.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import ToastBanner from '@/components/ToastBanner.vue'

const route = useRoute()
const router = useRouter()
const { timBai } = useData()
const { dialog, dongHoi, footerText } = useUi()

function handleEscape(e) {
  if (e.key !== 'Escape') return
  if (dialog.value) {
    dongHoi()
    return
  }
  if (route.name === 'study') {
    router.push({ name: 'lesson', params: { lessonId: route.params.lessonId } })
  } else if (route.name === 'custom-study') {
    const target = route.query.source === 'favorites' ? 'favorites' : 'review'
    router.push({ name: target })
  } else if (route.name === 'lesson') {
    const b = timBai(route.params.lessonId)
    if (b) router.push({ name: 'section', params: { cap: b.cap, phan: b.phan } })
  } else if (route.name === 'section') {
    router.push({ name: 'level', params: { cap: route.params.cap } })
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleEscape)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleEscape)
})
</script>

<template>
  <TopNav />
  <main class="wrap">
    <Breadcrumb />
    <router-view />
    <footer class="foot">{{ footerText }}</footer>
  </main>
  <ConfirmDialog />
  <ToastBanner />
</template>
