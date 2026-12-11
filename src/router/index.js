import { createRouter, createWebHashHistory } from 'vue-router'
import LevelView from '@/views/LevelView.vue'
import SectionView from '@/views/SectionView.vue'
import LessonView from '@/views/LessonView.vue'
import StudyView from '@/views/StudyView.vue'
import KanaChartView from '@/views/KanaChartView.vue'
import DictionaryView from '@/views/DictionaryView.vue'
import ReviewView from '@/views/ReviewView.vue'
import FavoritesView from '@/views/FavoritesView.vue'
import StatsView from '@/views/StatsView.vue'

const routes = [
  { path: '/', redirect: '/level/N5' },
  { path: '/level/:cap', name: 'level', component: LevelView },
  { path: '/level/:cap/:phan', name: 'section', component: SectionView },
  { path: '/lesson/:lessonId', name: 'lesson', component: LessonView },
  { path: '/lesson/:lessonId/study/:modeId', name: 'study', component: StudyView },
  { path: '/kana-chart', name: 'kana-chart', component: KanaChartView },
  { path: '/dictionary', name: 'dictionary', component: DictionaryView },
  { path: '/review', name: 'review', component: ReviewView },
  { path: '/favorites', name: 'favorites', component: FavoritesView },
  { path: '/stats', name: 'stats', component: StatsView },
  { path: '/practice/:modeId', name: 'custom-study', component: StudyView },
  { path: '/:pathMatch(.*)*', redirect: '/level/N5' }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  }
})

export default router
