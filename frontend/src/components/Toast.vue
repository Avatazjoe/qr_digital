<template>
  <TransitionGroup
    tag="div"
    class="fixed bottom-5 right-5 z-[100] flex flex-col gap-2"
    enter-active-class="transition duration-300 ease-out"
    enter-from-class="transform translate-x-20 opacity-0"
    enter-to-class="transform translate-x-0 opacity-100"
    leave-active-class="transition duration-200 ease-in"
    leave-from-class="transform translate-x-0 opacity-100"
    leave-to-class="transform translate-x-20 opacity-0"
  >
    <div
      v-for="toast in toasts"
      :key="toast.id"
      class="flex items-center p-4 min-w-[300px] rounded-lg shadow-lg border border-gray-100"
      :class="[
        toast.type === 'success' ? 'bg-white text-green-800' :
        toast.type === 'error' ? 'bg-white text-red-800' : 'bg-white text-blue-800'
      ]"
    >
      <div class="mr-3 text-xl">
        <span v-if="toast.type === 'success'">✅</span>
        <span v-else-if="toast.type === 'error'">❌</span>
        <span v-else>ℹ️</span>
      </div>
      <div class="flex-1 text-sm font-medium">
        {{ toast.message }}
      </div>
      <button @click="remove(toast.id)" class="ml-4 text-gray-400 hover:text-gray-600">
        ✕
      </button>
    </div>
  </TransitionGroup>
</template>

<script setup>
import { useToast } from '../composables/useToast'

const { toasts, remove } = useToast()
</script>
