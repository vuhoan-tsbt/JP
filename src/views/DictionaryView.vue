<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { CAPS, PHAN } from '@/utils/constants'
import { chuan, boDau } from '@/utils/text'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import { useUi } from '@/composables/useUi'

const { uniqueItems } = useData()
const { mucDo, coSao, doiSao } = useProgress()
const { phat, thoiPhat, isPlaying } = useAudio()
const { setFooter } = useUi()

const query = ref('')
const capFilter = ref('ALL')
const phanFilter = ref('ALL')
const statusFilter = ref('ALL')
const limit = ref(60)

const phanOptions = PHAN.filter(p => !['nghe', 'kiemtra'].includes(p.id))

watch([query, capFilter, phanFilter, statusFilter], () => {
  limit.value = 60
})

const filtered = computed(() => {
  const raw = query.value.trim()
  const q = chuan(raw)
  const qNoAccent = boDau(raw)

  return uniqueItems.filter(m => {
    if (capFilter.value !== 'ALL' && m._cap !== capFilter.value) return false
    if (phanFilter.value !== 'ALL' && m._phan !== phanFilter.value) return false
    if (statusFilter.value === 'ok' && mucDo(m) < 2) return false
    if (statusFilter.value === 'go' && mucDo(m) !== 1) return false
    if (statusFilter.value === 'no' && mucDo(m) !== 0) return false
    if (statusFilter.value === 'star' && !coSao(m)) return false

    if (!raw) return true
    const jaText = `${m.t || ''} ${m.d || ''} ${m.on || ''} ${m.kun || ''} ${m.vd || ''}`
    return (
      jaText.includes(raw) ||
      chuan(m.r).includes(q) ||
      chuan(m.v).includes(q) ||
      boDau(m.v).includes(qNoAccent) ||
      boDau(m.vdv || '').includes(qNoAccent)
    )
  })
})

const visibleItems = computed(() => filtered.value.slice(0, limit.value))

function phanLabel(id) {
  return PHAN.find(p => p.id === id)?.t || id
}

onMounted(() => {
  setFooter('Tra cứu toàn bộ kho dữ liệu N5–N3 theo chữ Hán, Kana, Romaji hoặc tiếng Việt không dấu.')
})

onUnmounted(() => thoiPhat())
</script>

<template>
  <div>
    <div class="hero" style="padding-bottom: 10px">
      <h1>Tra từ toàn bộ N5–N3</h1>
      <p>
        Tìm nhanh trong {{ uniqueItems.length.toLocaleString('vi-VN') }} mục từ vựng, Kanji, ngữ pháp và bảng chữ. Hỗ trợ gõ tiếng Việt không dấu hoặc Romaji.
      </p>
    </div>

    <div class="tools" style="margin-top: 12px">
      <input
        v-model="query"
        class="search"
        placeholder="Nhập chữ Nhật, romaji (vd: taberu), hoặc nghĩa (vd: an uong)…"
        autocomplete="off"
        spellcheck="false"
      />
      <select v-model="capFilter" class="select" aria-label="Lọc trình độ">
        <option value="ALL">Mọi cấp độ</option>
        <option v-for="c in CAPS" :key="c" :value="c">{{ c }}</option>
      </select>
      <select v-model="phanFilter" class="select" aria-label="Lọc loại">
        <option value="ALL">Mọi phần</option>
        <option v-for="p in phanOptions" :key="p.id" :value="p.id">{{ p.t }}</option>
      </select>
      <select v-model="statusFilter" class="select" aria-label="Lọc trạng thái">
        <option value="ALL">Mọi trạng thái</option>
        <option value="ok">Đã thuộc</option>
        <option value="go">Đang học</option>
        <option value="no">Chưa học</option>
        <option value="star">Đã gắn sao ★</option>
      </select>
    </div>

    <div style="font-size: 13px; color: var(--ink-3); margin-bottom: 10px">
      Tìm thấy <b style="color: var(--ink)">{{ filtered.length.toLocaleString('vi-VN') }}</b> mục
      <template v-if="filtered.length > visibleItems.length">
        (đang hiện {{ visibleItems.length }} mục đầu)
      </template>
    </div>

    <div class="rows">
      <div v-for="(m, idx) in visibleItems" :key="idx" class="row">
        <span class="no">
          <span class="lvl" :class="`l${mucDo(m)}`"></span>
        </span>
        <span class="jp ja">
          {{ m.t }}
          <small v-if="m.d && m.d !== m.t">{{ m.d }}</small>
        </span>
        <span class="vi">
          {{ m.v }}
          <em>
            <template v-if="m.on || m.kun">{{ m.on || '–' }} · {{ m.kun || '–' }} · </template>{{ m.r }}<template v-if="m.vd"> · {{ m.vd }} = {{ m.vdv || '' }}</template>
          </em>
          <span class="meta-tags">
            <span class="meta-tag">{{ m._cap }}</span>
            <span class="meta-tag">{{ phanLabel(m._phan) }}</span>
            <router-link
              v-if="m._baiId"
              :to="{ name: 'lesson', params: { lessonId: m._baiId } }"
              class="meta-tag"
              style="color: var(--accent)"
            >
              {{ m._baiTitle }} ↗
            </router-link>
          </span>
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
            v-if="m.vd"
            class="mini speak"
            :class="{ on: isPlaying(m, true) }"
            title="Nghe ví dụ"
            @click="phat(m, true)"
          >
            例
          </button>
          <button
            class="mini"
            :class="{ on: coSao(m) }"
            title="Đánh dấu sao"
            @click="doiSao(m)"
          >
            ★
          </button>
        </span>
      </div>

      <div v-if="!filtered.length" class="empty-box" style="margin-top: 14px">
        <div class="em-ic">🔎</div>
        <h3>Không tìm thấy kết quả</h3>
        <p>Thử bỏ bớt bộ lọc hoặc gõ từ khoá ngắn hơn.</p>
      </div>
    </div>

    <div
      v-if="filtered.length > visibleItems.length"
      style="display: flex; justify-content: center; margin-top: 18px"
    >
      <button class="btn ghost" @click="limit += 60">
        Xem thêm ({{ filtered.length - visibleItems.length }} mục còn lại)
      </button>
    </div>
  </div>
</template>
