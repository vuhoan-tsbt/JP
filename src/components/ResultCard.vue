<script setup>
defineProps({
  tieuDe: { type: String, required: true },
  diem: { type: [Number, String], required: true },
  tong: { type: [Number, String], default: '' },
  unit: { type: String, default: '' },
  loi: { type: String, default: '' },
  sai: { type: Array, default: () => [] },
  againLabel: { type: String, default: 'Làm lại' },
  backLabel: { type: String, default: 'Về bài' }
})

defineEmits(['again', 'back'])
</script>

<template>
  <div class="result">
    <div class="big">
      {{ diem }}<small v-if="tong !== ''">/{{ tong }}</small><small v-else-if="unit">{{ unit }}</small>
    </div>
    <h3>{{ tieuDe }}</h3>
    <p v-if="loi">{{ loi }}</p>
    <div class="acts">
      <button class="btn" @click="$emit('again')">{{ againLabel }}</button>
      <button class="btn ghost" @click="$emit('back')">{{ backLabel }}</button>
    </div>
    <slot name="extra" />
    <div v-if="sai && sai.length" class="misslist">
      <h4>{{ sai.length }} mục cần xem lại</h4>
      <div v-for="(m, idx) in sai" :key="idx" class="missrow">
        <b class="ja">{{ m.t }}</b>
        <span>{{ m.r }} — {{ m.v }}</span>
      </div>
    </div>
  </div>
</template>
