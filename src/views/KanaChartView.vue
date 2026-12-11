<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { KANA_GROUPS } from '@/utils/constants'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useAudio } from '@/composables/useAudio'
import { useUi } from '@/composables/useUi'

const { kanaMap, baiCua } = useData()
const { mucDo, coSao, doiSao, datMuc } = useProgress()
const { phat, thoiPhat, isPlaying } = useAudio()
const { setFooter } = useUi()

const script = ref('hiragana') // 'hiragana' | 'katakana'
const group = ref('basic') // 'basic' | 'dakuon' | 'youon'
const selectedChar = ref('あ')

const rows = computed(() => KANA_GROUPS[script.value][group.value])
const flatCells = computed(() => rows.value.flat())

const selectedItem = computed(() => kanaMap.get(selectedChar.value) || null)
const kanaLessons = computed(() => baiCua('N5', 'kana'))

function selectCell(ch) {
  if (!ch) return
  selectedChar.value = ch
  const m = kanaMap.get(ch)
  if (m) phat(m, false)
}

function switchScript(next) {
  script.value = next
  const first = KANA_GROUPS[next][group.value].flat().find(Boolean)
  if (first) selectedChar.value = first
}

function switchGroup(next) {
  group.value = next
  const first = KANA_GROUPS[script.value][next].flat().find(Boolean)
  if (first) selectedChar.value = first
}

onMounted(() => {
  setFooter('Bấm vào bất kỳ ô chữ nào để nghe phát âm chuẩn và xem từ ví dụ.')
})

onUnmounted(() => {
  thoiPhat()
})
</script>

<template>
  <div>
    <div class="hero" style="padding-bottom: 14px">
      <h1>Bảng chữ cái Kana</h1>
      <p>
        Tra cứu nhanh 208 chữ Hiragana &amp; Katakana (cơ bản, biến âm và âm ghép). Bấm từng ô để nghe giọng Nhật thu sẵn.
      </p>

      <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin-top: 16px">
        <div class="seg-tabs">
          <button
            class="seg-tab"
            :class="{ on: script === 'hiragana' }"
            @click="switchScript('hiragana')"
          >
            あ Hiragana
          </button>
          <button
            class="seg-tab"
            :class="{ on: script === 'katakana' }"
            @click="switchScript('katakana')"
          >
            ア Katakana
          </button>
        </div>

        <div class="seg-tabs">
          <button
            class="seg-tab"
            :class="{ on: group === 'basic' }"
            @click="switchGroup('basic')"
          >
            Cơ bản (46)
          </button>
          <button
            class="seg-tab"
            :class="{ on: group === 'dakuon' }"
            @click="switchGroup('dakuon')"
          >
            Biến âm (25)
          </button>
          <button
            class="seg-tab"
            :class="{ on: group === 'youon' }"
            @click="switchGroup('youon')"
          >
            Âm ghép (33)
          </button>
        </div>

        <router-link
          :to="{ name: 'section', params: { cap: 'N5', phan: 'kana' } }"
          class="btn ghost sm"
          style="margin-left: auto"
        >
          Luyện theo {{ kanaLessons.length }} bài →
        </router-link>
      </div>
    </div>

    <div v-if="selectedItem" class="kana-detail">
      <div class="big-ch">{{ selectedItem.t }}</div>
      <div style="flex: 1 1 220px">
        <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap">
          <span class="mono" style="font-size: 22px; font-weight: 700; color: var(--accent)">
            {{ selectedItem.r }}
          </span>
          <span style="color: var(--ink-2)">đọc gần như: <b>{{ selectedItem.v }}</b></span>
          <span class="pill-tag">{{ selectedItem.p }}</span>
        </div>
        <div v-if="selectedItem.vd" style="margin-top: 6px; font-size: 15px">
          Ví dụ: <b class="ja" style="font-size: 18px">{{ selectedItem.vd }}</b> — {{ selectedItem.vdv }}
        </div>
      </div>
      <div style="display: flex; gap: 8px; flex-wrap: wrap">
        <button
          class="btn sm"
          @click="phat(selectedItem, false)"
        >
          🔊 Nghe chữ
        </button>
        <button
          v-if="selectedItem.vd"
          class="btn ghost sm"
          @click="phat(selectedItem, true)"
        >
          例 Nghe ví dụ
        </button>
        <button
          class="btn ghost sm"
          :class="{ on: coSao(selectedItem) }"
          @click="doiSao(selectedItem)"
        >
          {{ coSao(selectedItem) ? '★ Đã lưu' : '☆ Đánh dấu' }}
        </button>
        <button
          class="btn ghost sm"
          :class="{ on: mucDo(selectedItem) >= 2 }"
          @click="datMuc(selectedItem, mucDo(selectedItem) >= 2 ? 0 : 2)"
        >
          {{ mucDo(selectedItem) >= 2 ? '✓ Đã thuộc' : 'Đánh dấu thuộc' }}
        </button>
      </div>
    </div>

    <div class="kana-grid" :class="{ 'cols-3': group === 'youon' }">
      <template v-for="(ch, idx) in flatCells" :key="idx">
        <button
          v-if="ch"
          class="kana-cell"
          :class="{
            active: selectedChar === ch || (kanaMap.get(ch) && isPlaying(kanaMap.get(ch), false))
          }"
          @click="selectCell(ch)"
        >
          <span
            v-if="kanaMap.get(ch)"
            class="kdot"
            :class="`l${mucDo(kanaMap.get(ch))}`"
          ></span>
          <span class="ch">{{ ch }}</span>
          <span class="ro">{{ kanaMap.get(ch)?.r || '' }}</span>
          <span class="vn">{{ kanaMap.get(ch)?.v || '' }}</span>
        </button>
        <div v-else class="kana-cell empty"></div>
      </template>
    </div>
  </div>
</template>
