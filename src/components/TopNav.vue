<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { CAPS } from '@/utils/constants'
import { useTheme } from '@/composables/useTheme'
import { useProgress } from '@/composables/useProgress'
import { useData } from '@/composables/useData'

const route = useRoute()
const router = useRouter()
const { toggleTheme } = useTheme()
const { totalStarred, totalInProgress } = useProgress()
const { timBai } = useData()

const activeCap = computed(() => {
  if (route.params.cap && CAPS.includes(route.params.cap)) {
    return route.params.cap
  }
  if (route.params.lessonId) {
    const b = timBai(route.params.lessonId)
    if (b) return b.cap
  }
  return 'N5'
})

const isLearnRoute = computed(() =>
  ['level', 'section', 'lesson', 'study'].includes(route.name)
)

function goCap(cap) {
  router.push({ name: 'level', params: { cap } })
}
</script>

<template>
  <header class="top">
    <div class="wrap top-in">
      <router-link :to="{ name: 'level', params: { cap: activeCap } }" class="brand">
        <span class="ja">日</span>Học Tiếng Nhật
      </router-link>

      <nav class="nav-tabs" aria-label="Điều hướng chính">
        <router-link
          :to="{ name: 'level', params: { cap: activeCap } }"
          class="nav-tab"
          :class="{ on: isLearnRoute }"
        >
          Học bài
        </router-link>
        <router-link
          :to="{ name: 'kana-chart' }"
          class="nav-tab"
          :class="{ on: route.name === 'kana-chart' }"
        >
          Bảng chữ
        </router-link>
        <router-link
          :to="{ name: 'dictionary' }"
          class="nav-tab"
          :class="{ on: route.name === 'dictionary' }"
        >
          Tra từ
        </router-link>
        <router-link
          :to="{ name: 'review' }"
          class="nav-tab"
          :class="{ on: route.name === 'review' || route.name === 'custom-study' }"
        >
          Ôn tập
          <span v-if="totalInProgress" class="nav-badge">{{ totalInProgress }}</span>
        </router-link>
        <router-link
          :to="{ name: 'favorites' }"
          class="nav-tab"
          :class="{ on: route.name === 'favorites' }"
        >
          ★ Yêu thích
          <span v-if="totalStarred" class="nav-badge">{{ totalStarred }}</span>
        </router-link>
        <router-link
          :to="{ name: 'stats' }"
          class="nav-tab"
          :class="{ on: route.name === 'stats' }"
        >
          Tiến độ
        </router-link>
      </nav>

      <div class="top-right">
        <nav class="caps" aria-label="Trình độ JLPT">
          <button
            v-for="c in CAPS"
            :key="c"
            class="cap"
            :class="{ on: isLearnRoute && activeCap === c }"
            @click="goCap(c)"
          >
            {{ c }}
          </button>
        </nav>
        <button class="icon" title="Đổi sáng / tối" @click="toggleTheme">◐</button>
      </div>
    </div>
  </header>
</template>
