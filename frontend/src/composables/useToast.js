import { ref } from 'vue'

const toasts = ref([])

export function useToast() {
  const add = (message, type = 'success', duration = 3000) => {
    const id = Date.now()
    toasts.value.push({ id, message, type })

    setTimeout(() => {
      remove(id)
    }, duration)
  }

  const remove = (id) => {
    const index = toasts.value.findIndex(t => t.id === id)
    if (index !== -1) {
      toasts.value.splice(index, 1)
    }
  }

  const success = (message) => add(message, 'success')
  const error = (message) => add(message, 'error')
  const info = (message) => add(message, 'info')

  return {
    toasts,
    add,
    remove,
    success,
    error,
    info
  }
}
