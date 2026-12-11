<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { CAPS, PHAN, CACH } from '@/utils/constants'
import { chuan, boDau } from '@/utils/text'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import { useUi } from '@/composables/useUi'

const router = useRouter()
const { uniqueItems } = useData()
const { ST, mucDo, coSao, doiSao } = useProgress()
const { phat, thoiPhat, docCaBai, isReadingAll, isPlaying } = useAudio()
const { bao, hoiLai, setFooter } = useUi()

const query = ref('')
const capFilter = ref('ALL')
const phanFilter = ref('ALL')

const phanOptions = PHAN.filter(p => !['nghe', 'kiemtra'].includes(p.id))
const studyModes = CACH.filter(c => c.id !== 'nghe-hieu')

const starredItems = computed(() =>
  uniqueItems.filter(m => coSao(m))
)

const filtered = computed(() => {
  const raw = query.value.trim()
  const q = chuan(raw)
  const qNoAccent = boDau(raw)
  return starredItems.value.filter(m => {
    if (capFilter.value !== 'ALL' && m._cap !== capFilter.value) return false
    if (phanFilter.value !== 'ALL' && m._phan !== phanFilter.value) return false
    if (!raw) return true
    return (
      `${m.t} ${m.d || ''}`.includes(raw) ||
      chuan(m.r).includes(q) ||
      boDau(m.v).includes(qNoAccent)
    )
  })
})

function startPractice(modeId) {
  if (!filtered.value.length) return
  router.push({
    name: 'custom-study',
    params: { modeId },
    query: {
      source: 'favorites',
      filter: 'starred',
      cap: capFilter.value,
      phan: phanFilter.value
    }
  })
}

function clearAllStars() {
  hoiLai(
    'Bỏ tất cả dấu sao ★?',
    `Toàn bộ ${starredItems.value.length} mục đã đánh dấu sẽ bị bỏ khỏi danh sách Yêu thích. Tiến độ thuộc bài vẫn giữ nguyên.`,
    'Bỏ hết sao',
    () => {
      for (const k of Object.keys(ST.sao)) {
        delete ST.sao[k]
      }
      try {
        localStorage.setItem('tiengnhat.v1', JSON.stringify(ST))
      } catch {}
      bao('Đã xoá toàn bộ danh sách yêu thích.')
    }
  )
}

onMounted(() => {
  setFooter('Bấm nút ★ trên bất kỳ từ, chữ Kanji hay mẫu ngữ pháp nào để lưu vào đây luyện riêng.')
})

onUnmounted(() => thoiPhat())
</script>

<template>
  <div>
    <div class="hero" style="padding-bottom: 12px">
      <h1>Danh sách yêu thích ★</h1>
      <p>
        Nơi gom mọi từ khó nhớ, Kanji hay nhầm hoặc mẫu câu quan trọng bạn đã gắn sao trong quá trình học.
      </p>
    </div>

    <template v-if="starredItems.length">
      <div class="modes">
        <button
          v-for="c in studyModes"
          :key="c.id"
          class="mode"
          :disabled="!filtered.length"
          @click="startPractice(c.id)"
        >
          <span class="t">{{ c.t }}</span>
          <span class="d">{{ c.d }}</span>
          <span class="best">{{ filtered.length }} mục ★</span>
        </button>
      </div>

      <div class="tools">
        <input
          v-model="query"
          class="search"
          placeholder="Lọc trong danh sách sao…"
          autocomplete="off"
          spellcheck="false"
        />
        <select v-model="capFilter" class="select">
          <option value="ALL">Mọi cấp</option>
          <option v-for="c in CAPS" :key="c" :value="c">{{ c }}</option>
        </select>
        <select v-model="phanFilter" class="select">
          <option value="ALL">Mọi phần</option>
          <option v-for="p in phanOptions" :key="p.id" :value="p.id">{{ p.t }}</option>
        </select>
        <button
          class="btn ghost sm"
          :class="{ on: isReadingAll }"
          @click="docCaBai(filtered)"
        >
          {{ isReadingAll ? '⏹ Dừng đọc' : '🔊 Đọc danh sách' }}
        </button>
        <button class="btn ghost sm" @click="clearAllStars">Bỏ tất cả ★</button>
      </div>

      <div class="rows">
        <div v-for="(m, idx) in filtered" :key="idx" class="row">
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
              {{ m.r }}<template v-if="m.vd"> · {{ m.vd }} = {{ m.vdv || '' }}</template>
            </em>
            <span class="meta-tags">
              <span class="meta-tag">{{ m._cap }}</span>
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
              class="mini on"
              title="Bỏ sao"
              @click="doiSao(m)"
            >
              ★
            </button>
          </span>
        </div>
      </div>
    </template>

    <div v-else class="empty-box">
      <div class="em-ic">☆</div>
      <h3>Chưa có mục nào được gắn sao</h3>
      <p>
        Khi học từ vựng, Kanji, ngữ pháp hoặc tra từ, bấm nút ★ để lưu mục cần chú ý vào đây và tạo bài luyện riêng.
      </p>
      <div style="display: flex; gap: 10px; justify-content: center; flex-wrap: wrap">
        <router-link :to="{ name: 'level', params: { cap: 'N5' } }" class="btn">Bắt đầu học N5</router-link>
        <router-link :to="{ name: 'dictionary' }" class="btn ghost">Mở Tra từ</router-link>
      </div>
    </div>
  </div>
</template>
