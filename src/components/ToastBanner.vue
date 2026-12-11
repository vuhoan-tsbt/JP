<script setup>
import { useUi } from '@/composables/useUi'

const { toastMessage } = useUi()
</script>

<template>
  <div v-if="toastMessage" class="toast" role="status">{{ toastMessage }}</div>
</template>
