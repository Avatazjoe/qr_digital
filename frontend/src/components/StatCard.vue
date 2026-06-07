<template>
  <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
    <h3 class="text-sm font-medium text-gray-500">{{ title }}</h3>
    <p class="text-2xl font-bold text-gray-900 mt-2">{{ value }}</p>
    <p class="text-xs mt-2" :class="changeColor">{{ change }}</p>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: String,
  value: String,
  change: String,
  color: String
})

const changeColor = computed(() => {
  if (props.change.includes('+')) return 'text-green-600'
  if (props.change.includes('-')) return 'text-red-600'
  return 'text-gray-500'
})
</script>
