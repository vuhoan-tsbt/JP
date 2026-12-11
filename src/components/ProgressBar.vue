<script setup>
import { computed } from 'vue'

const props = defineProps({
  thuoc: { type: Number, required: true },
  hoc: { type: Number, required: true },
  tong: { type: Number, required: true },
  maxWidth: { type: String, default: '' }
})

const pcOk = computed(() => (props.tong ? `${((props.thuoc / props.tong) * 100).toFixed(1)}%` : '0%'))
const pcGo = computed(() => (props.tong ? `${((props.hoc / props.tong) * 100).toFixed(1)}%` : '0%'))
</script>

<template>
  <span class="bar" :style="maxWidth ? { maxWidth } : undefined">
    <i class="b-ok" :style="{ width: pcOk }"></i>
    <i class="b-go" :style="{ width: pcGo }"></i>
  </span>
</template>
