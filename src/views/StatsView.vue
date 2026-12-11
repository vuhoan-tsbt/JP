<script setup>
import { ref, computed, onMounted } from 'vue'
import { CAPS, PHAN, MUC_TIEU } from '@/utils/constants'
import { useData } from '@/composables/useData'
import { useProgress } from '@/composables/useProgress'
import { useUi } from '@/composables/useUi'
import ProgressBar from '@/components/ProgressBar.vue'

const { uniqueItems, baiCua, mucCua, mucDon, timBai } = useData()
const {
  ST,
  tienDo,
  totalStarred,
  totalInProgress,
  totalMastered,
  xuatDuLieu,
  nhapDuLieu,
  xoaTatCa
} = useProgress()
const { bao, hoiLai, setFooter } = useUi()

const fileInputRef = ref(null)

const levelSummaries = computed(() =>
  CAPS.map(cap => {
    const sections = PHAN.filter(p => !['kiemtra', 'nghe'].includes(p.id))
      .filter(p => p.id !== 'kana' || baiCua(cap, 'kana').length > 0)
      .map(p => ({
        p,
        td: tienDo(mucCua(cap, p.id)),
        lessons: baiCua(cap, p.id).length
      }))

    const allCapItems = sections.reduce((acc, s) => acc.concat(mucCua(cap, s.p.id)), [])
    const td = tienDo(allCapItems)
    const coverage = ['tu', 'kanji', 'nguphap'].map(id => {
      const co = mucDon(cap, id)
      const can = MUC_TIEU[cap][id]
      return {
        id,
        ten: PHAN.find(p => p.id === id)?.t || id,
        co,
        can,
        pct: Math.min(100, Math.round((co / can) * 100))
      }
    })
    return { cap, sections, td, coverage }
  })
)

const testRecords = computed(() =>
  Object.entries(ST.kt)
    .map(([id, rec]) => ({
      id,
      title: timBai(id)?.title || id,
      ...rec
    }))
    .sort((a, b) => (b.luc || 0) - (a.luc || 0))
)

const matchRecords = computed(() =>
  Object.entries(ST.ghep)
    .map(([id, sec]) => ({
      id,
      title: timBai(id)?.title || id,
      sec
    }))
    .sort((a, b) => a.sec - b.sec)
)

function downloadBackup() {
  const json = xuatDuLieu()
  const blob = new Blob([json], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `tieng-nhat-backup-${new Date().toISOString().slice(0, 10)}.json`
  a.click()
  URL.revokeObjectURL(url)
  bao('Đã tải file sao lưu tiến độ.')
}

function triggerImport() {
  fileInputRef.value?.click()
}

function onFileSelected(e) {
  const file = e.target.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    try {
      nhapDuLieu(String(reader.result || ''))
      bao('Đã khôi phục tiến độ thành công!')
    } catch (err) {
      bao('File sao lưu không hợp lệ.')
    }
    e.target.value = ''
  }
  reader.readAsText(file)
}

function confirmResetAll() {
  hoiLai(
    'Xoá toàn bộ tiến độ học?',
    'Tất cả dữ liệu đã thuộc, đang học, dấu sao, kỷ lục ghép thẻ và lịch sử kiểm tra sẽ bị xoá sạch.',
    'Xoá toàn bộ',
    () => {
      xoaTatCa()
      bao('Đã xoá sạch toàn bộ tiến độ.')
    }
  )
}

function formatDate(ts) {
  if (!ts) return ''
  try {
    return new Date(ts).toLocaleDateString('vi-VN')
  } catch {
    return ''
  }
}

onMounted(() => {
  setFooter('Nên thỉnh thoảng sao lưu file JSON nếu bạn muốn chuyển tiến độ sang máy hoặc trình duyệt khác.')
})
</script>

<template>
  <div>
    <div class="hero" style="padding-bottom: 12px">
      <h1>Thống kê &amp; Tiến độ</h1>
      <p>
        Tổng quan quá trình học tiếng Nhật từ N5 đến N3, kỷ lục cá nhân và công cụ sao lưu dữ liệu.
      </p>
      <div class="tiles">
        <div class="tile">
          <div class="n">{{ uniqueItems.length }}</div>
          <div class="l">tổng mục N5–N3</div>
        </div>
        <div class="tile ok">
          <div class="n">{{ totalMastered }}</div>
          <div class="l">đã thuộc</div>
        </div>
        <div class="tile go">
          <div class="n">{{ totalInProgress }}</div>
          <div class="l">đang học</div>
        </div>
        <div class="tile ac">
          <div class="n">{{ totalStarred }}</div>
          <div class="l">đã gắn sao ★</div>
        </div>
        <div class="tile">
          <div class="n">{{ testRecords.length }}</div>
          <div class="l">bài đã kiểm tra</div>
        </div>
      </div>
    </div>

    <div class="stats-grid">
      <div v-for="lv in levelSummaries" :key="lv.cap" class="panel" style="margin-top: 0">
        <div style="display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 10px">
          <h3 style="margin: 0">Trình độ {{ lv.cap }}</h3>
          <router-link
            :to="{ name: 'level', params: { cap: lv.cap } }"
            style="font-size: 13px; color: var(--accent); font-weight: 600"
          >
            Vào học →
          </router-link>
        </div>

        <ProgressBar :thuoc="lv.td.thuoc" :hoc="lv.td.hoc" :tong="lv.td.tong" />
        <div class="legend" style="margin: 6px 0 14px">
          <span><span class="dot ok"></span>{{ lv.td.thuoc }} thuộc</span>
          <span><span class="dot go"></span>{{ lv.td.hoc }} đang học</span>
          <span><span class="dot no"></span>{{ lv.td.chua }} chưa</span>
        </div>

        <div style="display: flex; flex-direction: column; gap: 10px">
          <div v-for="s in lv.sections" :key="s.p.id">
            <div style="display: flex; justify-content: space-between; font-size: 13.5px">
              <span>{{ s.p.t }}</span>
              <span class="mono" style="color: var(--ink-3)">{{ s.td.thuoc }}/{{ s.td.tong }}</span>
            </div>
            <ProgressBar :thuoc="s.td.thuoc" :hoc="s.td.hoc" :tong="s.td.tong" />
          </div>
        </div>

        <div style="margin-top: 14px; padding-top: 12px; border-top: 1px solid var(--line); font-size: 12.5px; color: var(--ink-3)">
          Độ phủ kho chuẩn {{ lv.cap }}:
          <span v-for="(c, idx) in lv.coverage" :key="c.id">
            <span v-if="idx > 0"> · </span>{{ c.ten }} {{ c.co }}/{{ c.can }}
          </span>
        </div>
      </div>
    </div>

    <div class="stats-grid">
      <div class="panel" style="margin-top: 0">
        <h3>Điểm kiểm tra gần đây</h3>
        <div v-if="testRecords.length" class="rows">
          <div
            v-for="r in testRecords.slice(0, 10)"
            :key="r.id"
            class="missrow"
            style="align-items: center"
          >
            <router-link :to="{ name: 'lesson', params: { lessonId: r.id } }" style="color: var(--accent); font-weight: 500">
              {{ r.title }}
            </router-link>
            <span class="mono">
              <b>{{ r.diem }}/{{ r.tong }}</b>
              <small v-if="r.luc" style="color: var(--ink-3); margin-left: 8px">{{ formatDate(r.luc) }}</small>
            </span>
          </div>
        </div>
        <p v-else style="color: var(--ink-3); font-size: 14px; margin: 0">
          Chưa có bài kiểm tra nào được chấm.
        </p>
      </div>

      <div class="panel" style="margin-top: 0">
        <h3>Kỷ lục Ghép thẻ nhanh nhất</h3>
        <div v-if="matchRecords.length" class="rows">
          <div
            v-for="r in matchRecords.slice(0, 10)"
            :key="r.id"
            class="missrow"
            style="align-items: center"
          >
            <router-link :to="{ name: 'lesson', params: { lessonId: r.id } }" style="color: var(--accent); font-weight: 500">
              {{ r.title }}
            </router-link>
            <span class="mono" style="color: var(--ok); font-weight: 600">
              {{ r.sec.toFixed(1) }} giây
            </span>
          </div>
        </div>
        <p v-else style="color: var(--ink-3); font-size: 14px; margin: 0">
          Chưa có kỷ lục ghép thẻ nào.
        </p>
      </div>
    </div>

    <div class="panel">
      <h3>Sao lưu &amp; Quản lý dữ liệu</h3>
      <p style="font-size: 14px; color: var(--ink-2); margin: 0 0 14px">
        Dữ liệu tiến độ đang được lưu cục bộ trong trình duyệt (<code class="mono">tiengnhat.v1</code>). Bạn có thể tải file sao lưu hoặc khôi phục lại bất cứ lúc nào.
      </p>
      <div style="display: flex; gap: 10px; flex-wrap: wrap">
        <button class="btn sm" @click="downloadBackup">⬇ Xuất file sao lưu (.json)</button>
        <button class="btn ghost sm" @click="triggerImport">⬆ Nhập file sao lưu</button>
        <button class="btn ghost sm" style="color: var(--bad); border-color: var(--bad)" @click="confirmResetAll">
          Xoá toàn bộ tiến độ
        </button>
      </div>
      <input
        ref="fileInputRef"
        type="file"
        accept="application/json,.json"
        class="hide"
        @change="onFileSelected"
      />
    </div>
  </div>
</template>
