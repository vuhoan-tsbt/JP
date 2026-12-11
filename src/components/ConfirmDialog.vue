<script setup>
import { useUi } from '@/composables/useUi'

const { dialog, dongHoi } = useUi()

function confirm() {
  const cb = dialog.value?.onConfirm
  dongHoi()
  if (cb) cb()
}
</script>

<template>
  <div v-if="dialog" class="veil" @click.self="dongHoi">
    <div class="dlg" role="dialog" aria-modal="true">
      <h3>{{ dialog.tieuDe }}</h3>
      <p>{{ dialog.loi }}</p>
      <div class="acts">
        <button class="btn ghost" @click="dongHoi">Thôi</button>
        <button class="btn" @click="confirm">{{ dialog.nhan }}</button>
      </div>
    </div>
  </div>
</template>
