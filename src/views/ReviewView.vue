<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { CAPS, PHAN, CACH } from '@/utils/constants'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import { useUi } from '@/composables/useUi'

const router = useRouter()
const { uniqueItems } = useData()
const { mucDo, coSao, doiSao, datMuc } = useProgress()
const { phat, thoiPhat, isPlaying } = useAudio()
const { setFooter } = useUi()

const filterType = ref('mixed') // 'learning' | 'starred' | 'mixed' | 'random'
const capFilter = ref('ALL')
const phanFilter = ref('ALL')

const phanOptions = PHAN.filter(p => !['nghe', 'kiemtra'].includes(p.id))
const reviewModes = CACH.filter(c => c.id !== 'nghe-hieu')

const scopedItems = computed(() =>
  uniqueItems.filter(m => {
    if (capFilter.value !== 'ALL' && m._cap !== capFilter.value) return false
    if (phanFilter.value !== 'ALL' && m._phan !== phanFilter.value) return false
    return true
  })
)

const counts = computed(() => {
  let learning = 0
  let starred = 0
  let mixed = 0
  let unmastered = 0
  for (const m of scopedItems.value) {
    const l = mucDo(m) === 1
    const s = coSao(m)
    if (l) learning++
    if (s) starred++
    if (l || s) mixed++
    if (mucDo(m) < 2) unmastered++
  }
  return { learning, starred, mixed, unmastered }
})

const poolItems = computed(() => {
  if (filterType.value === 'learning') return scopedItems.value.filter(m => mucDo(m) === 1)
  if (filterType.value === 'starred') return scopedItems.value.filter(m => coSao(m))
  if (filterType.value === 'mixed') return scopedItems.value.filter(m => mucDo(m) === 1 || coSao(m))
  return scopedItems.value.filter(m => mucDo(m) < 2).slice(0, 30)
})

function startReview(modeId) {
  if (!poolItems.value.length) return
  router.push({
    name: 'custom-study',
    params: { modeId },
    query: {
      source: 'review',
      filter: filterType.value,
      cap: capFilter.value,
      phan: phanFilter.value
    }
  })
}

onMounted(() => {
  setFooter('Ôn tập gom các mục đang học hoặc đã gắn sao từ mọi bài để luyện tập trung.')
})

onUnmounted(() => thoiPhat())
</script>

<template>
  <div>
    <div class="hero" style="padding-bottom: 12px">
      <h1>Ôn tập thông minh</h1>
      <p>
        Gom các mục đang học dở, mục đã gắn sao ★ hoặc tạo nhanh phiên 30 mục ngẫu nhiên chưa thuộc để ôn mỗi ngày.
      </p>

      <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin-top: 16px">
        <div class="seg-tabs">
          <button
            class="seg-tab"
            :class="{ on: filterType === 'mixed' }"
            @click="filterType = 'mixed'"
          >
            Đang học + ★ ({{ counts.mixed }})
          </button>
          <button
            class="seg-tab"
            :class="{ on: filterType === 'learning' }"
            @click="filterType = 'learning'"
          >
            Đang học ({{ counts.learning }})
          </button>
          <button
            class="seg-tab"
            :class="{ on: filterType === 'starred' }"
            @click="filterType = 'starred'"
          >
            Yêu thích ★ ({{ counts.starred }})
          </button>
          <button
            class="seg-tab"
            :class="{ on: filterType === 'random' }"
            @click="filterType = 'random'"
          >
            30 mục ngẫu nhiên
          </button>
        </div>

        <select v-model="capFilter" class="select" aria-label="Cấp độ">
          <option value="ALL">Mọi cấp (N5–N3)</option>
          <option v-for="c in CAPS" :key="c" :value="c">{{ c }}</option>
        </select>
        <select v-model="phanFilter" class="select" aria-label="Phần">
          <option value="ALL">Mọi phần</option>
          <option v-for="p in phanOptions" :key="p.id" :value="p.id">{{ p.t }}</option>
        </select>
      </div>
    </div>

    <div v-if="poolItems.length">
      <div class="modes">
        <button
          v-for="c in reviewModes"
          :key="c.id"
          class="mode"
          @click="startReview(c.id)"
        >
          <span class="t">{{ c.t }}</span>
          <span class="d">{{ c.d }}</span>
          <span class="best">{{ Math.min(poolItems.length, 60) }} mục sẵn sàng</span>
        </button>
      </div>

      <div style="margin-top: 22px; margin-bottom: 8px; font-size: 13.5px; color: var(--ink-3)">
        Danh sách mục sẽ ôn ({{ poolItems.length }} mục{{ poolItems.length > 50 ? ', hiển thị 50 mục đầu' : '' }}):
      </div>

      <div class="rows">
        <div v-for="(m, idx) in poolItems.slice(0, 50)" :key="idx" class="row">
          <span class="no">
            <span class="lvl" :class="`l${mucDo(m)}`"></span>
          </span>
          <span class="jp ja">
            {{ m.t }}
            <small v-if="m.d && m.d !== m.t">{{ m.d }}</small>
          </span>
          <span class="vi">
            {{ m.v }}
            <em>{{ m.r }} · {{ m._cap }}</em>
          </span>
          <span class="act">
            <button
              class="mini speak"
              :class="{ on: isPlaying(m, false) }"
              title="Nghe"
              @click="phat(m, false)"
            >
              🔊
            </button>
            <button
              class="mini"
              :class="{ on: coSao(m) }"
              title="Gắn sao"
              @click="doiSao(m)"
            >
              ★
            </button>
            <button
              class="mini"
              title="Đánh dấu đã thuộc"
              @click="datMuc(m, 2)"
            >
              ✓
            </button>
          </span>
        </div>
      </div>
    </div>

    <div v-else class="empty-box">
      <div class="em-ic">✨</div>
      <h3>Không có mục nào trong bộ lọc này</h3>
      <p>
        Bạn có thể chuyển sang chế độ <b>"30 mục ngẫu nhiên"</b> để luyện ngay, hoặc gắn sao ★ khi học bài để ôn tập trung tại đây.
      </p>
      <button class="btn" @click="filterType = 'random'">Mở 30 mục ngẫu nhiên</button>
    </div>
  </div>
</template>
