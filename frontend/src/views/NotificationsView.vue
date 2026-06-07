<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Push Notifications</h1>
      <button @click="fetchData" class="text-sm text-primary hover:underline">Refresh History</button>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Compose Form -->
      <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
        <h3 class="font-semibold text-gray-800 mb-4">Compose New Notification</h3>
        <form class="space-y-4" @submit.prevent="handleSendPush">
          <input v-model="form.title" type="text" placeholder="Title" required class="w-full p-3 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary/20 outline-none" />
          <textarea v-model="form.body" placeholder="Message body" rows="4" required class="w-full p-3 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary/20 outline-none"></textarea>
          <select v-model="form.target_segment" class="w-full p-3 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary/20 outline-none">
            <option value="all">All subscribers</option>
            <option value="gold">Gold tier</option>
            <option value="silver">Silver tier</option>
            <option value="new">New customers</option>
          </select>
          <div class="flex space-x-2">
            <button type="submit" :disabled="sending" class="flex-1 p-3 bg-primary text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors">
              {{ sending ? 'Sending...' : 'Send Now' }}
            </button>
            <button type="button" class="flex-1 p-3 border border-gray-200 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors">Schedule</button>
          </div>
        </form>
      </div>

      <!-- Recent History -->
      <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
        <h3 class="font-semibold text-gray-800 mb-4">Recent Sends</h3>
        <div v-if="loading" class="space-y-4 animate-pulse">
          <div v-for="i in 3" :key="i" class="h-16 bg-gray-100 rounded-lg"></div>
        </div>
        <div v-else class="space-y-4">
          <div v-for="notif in notifications" :key="notif.id" class="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg">
            <span class="text-xl">🔔</span>
            <div class="flex-1">
              <p class="text-sm font-medium text-gray-900">{{ notif.title }}</p>
              <p class="text-xs text-gray-500 mt-1">
                {{ formatDate(notif.sent_at) }} · {{ notif.delivery_rate }}% delivered · To: <span class="capitalize">{{ notif.target_segment }}</span>
              </p>
            </div>
          </div>
          <div v-if="!notifications.length" class="text-center py-12 text-gray-400">
            No notification history found.
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'
import { useToast } from '../composables/useToast'

const toast = useToast()
const loading = ref(false)
const sending = ref(false)
const notifications = ref([])

const form = ref({
  title: '',
  body: '',
  target_segment: 'all'
})

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.getNotifications()
    notifications.value = response.data.results || response.data
  } catch (error) {
    console.error('Failed to fetch notifications:', error)
    toast.error('Failed to load notification history')
  } finally {
    loading.value = false
  }
}

const handleSendPush = async () => {
  sending.value = true
  try {
    await api.sendPush(form.value)
    // Clear form
    form.value = { title: '', body: '', target_segment: 'all' }
    toast.success('Push notification triggered successfully!')
    await fetchData()
  } catch (error) {
    console.error('Failed to send push:', error)
    toast.error('Error sending notification.')
  } finally {
    sending.value = false
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

onMounted(fetchData)
</script>
