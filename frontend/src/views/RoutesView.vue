<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Routes & Quests</h1>
      <button @click="showCreateModal = true" class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-blue-700 transition-colors shadow-sm">New Route</button>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="grid grid-cols-1 lg:grid-cols-2 gap-6 animate-pulse">
      <div v-for="i in 2" :key="i" class="bg-gray-100 h-64 rounded-xl border border-gray-200"></div>
    </div>

    <!-- Routes Grid -->
    <div v-else class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div v-for="route in routes" :key="route.id" class="bg-white p-6 rounded-xl shadow-sm border border-gray-100 group relative">
        <div class="flex justify-between items-start mb-4">
          <div>
            <h3 class="font-semibold text-gray-900">{{ route.name }}</h3>
            <p class="text-sm text-gray-600">{{ route.checkpoints?.length || 0 }} checkpoints · {{ route.area }}</p>
          </div>
          <div class="flex items-center space-x-2">
            <span class="px-2 py-1 text-xs rounded-full" :class="route.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'">{{ route.status }}</span>
            <button @click="deleteRoute(route.id)" class="text-gray-300 hover:text-red-500 transition-colors opacity-0 group-hover:opacity-100">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
            </button>
          </div>
        </div>

        <div class="space-y-2 mb-4">
          <div v-for="(cp, idx) in route.checkpoints" :key="idx" class="flex items-center text-sm text-gray-600">
            <span class="w-6 h-6 rounded-full bg-primary/10 text-primary flex items-center justify-center text-xs mr-3">{{ idx + 1 }}</span>
            {{ typeof cp === 'string' ? cp : cp.name }}
          </div>
        </div>

        <div class="pt-4 border-t border-gray-100 text-sm text-gray-500 flex justify-between">
          <span>Reward: {{ route.reward_description }} + {{ route.reward_xp }} XP</span>
          <span>{{ route.completions }} completions</span>
        </div>
      </div>
      <div v-if="!routes.length" class="col-span-full py-12 text-center text-gray-400">
        No routes created yet. Start by building a discovery quest!
      </div>
    </div>

    <!-- Create Modal -->
    <div v-if="showCreateModal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div class="bg-white rounded-xl shadow-xl max-w-lg w-full p-6 space-y-6 max-h-[90vh] overflow-y-auto">
        <div class="flex justify-between items-center border-b border-gray-100 pb-4">
          <h2 class="text-xl font-bold">New Discovery Route</h2>
          <button @click="showCreateModal = false" class="text-gray-400 hover:text-gray-600">✕</button>
        </div>
        <form @submit.prevent="handleCreateRoute" class="space-y-4">
          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Route Name</label>
            <input v-model="form.name" type="text" placeholder="e.g., Lavapiés Street Art Trail" required class="w-full p-3 border border-gray-200 rounded-lg outline-none focus:ring-2 focus:ring-primary/20" />
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Discovery Area</label>
              <input v-model="form.area" type="text" placeholder="e.g., Madrid Center" required class="w-full p-3 border border-gray-200 rounded-lg outline-none" />
            </div>
            <div>
              <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Completion XP</label>
              <input v-model="form.reward_xp" type="number" required class="w-full p-3 border border-gray-200 rounded-lg outline-none" />
            </div>
          </div>

          <div>
            <label class="block text-xs font-medium text-gray-500 mb-2 uppercase">Checkpoints (Names or Locations)</label>
            <div class="space-y-2">
              <div v-for="(cp, index) in form.checkpoints" :key="index" class="flex items-center space-x-2">
                <input v-model="form.checkpoints[index]" type="text" placeholder="Checkpoint name" class="flex-1 p-2 border border-gray-200 rounded-lg outline-none" />
                <button type="button" @click="form.checkpoints.splice(index, 1)" class="text-red-400 hover:text-red-600">✕</button>
              </div>
              <button type="button" @click="form.checkpoints.push('')" class="text-sm text-primary hover:underline">+ Add Checkpoint</button>
            </div>
          </div>

          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Completion Reward Description</label>
            <textarea v-model="form.reward_description" placeholder="e.g., A voucher for a free tapa at any anchor point" rows="2" required class="w-full p-3 border border-gray-200 rounded-lg outline-none"></textarea>
          </div>

          <div class="flex space-x-3 pt-6 border-t border-gray-100">
            <button type="button" @click="showCreateModal = false" class="flex-1 p-3 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">Cancel</button>
            <button type="submit" :disabled="creating" class="flex-1 p-3 bg-primary text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors">
              {{ creating ? 'Building...' : 'Create Route' }}
            </button>
          </div>
        </form>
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
const creating = ref(false)
const routes = ref([])
const showCreateModal = ref(false)

const form = ref({
  name: '',
  description: '',
  area: '',
  status: 'active',
  reward_description: '',
  reward_xp: 500,
  checkpoints: ['']
})

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.getRoutes()
    routes.value = response.data.results || response.data
  } catch (error) {
    console.error('Failed to fetch routes:', error)
    toast.error('Failed to load discovery routes')
  } finally {
    loading.value = false
  }
}

const handleCreateRoute = async () => {
  creating.value = true
  try {
    // Filter out empty checkpoints
    const data = { ...form.value, checkpoints: form.value.checkpoints.filter(c => c.trim()) }
    await api.createRoute(data)
    toast.success('Discovery route built!')
    showCreateModal.value = false
    form.value = { name: '', description: '', area: '', status: 'active', reward_description: '', reward_xp: 500, checkpoints: [''] }
    await fetchData()
  } catch (error) {
    console.error('Failed to create route:', error)
    toast.error('Error building route. Please check all fields.')
  } finally {
    creating.value = false
  }
}

const deleteRoute = async (id) => {
  if (!confirm('Are you sure you want to delete this route?')) return
  try {
    await api.deleteRoute(id)
    toast.success('Route deleted')
    await fetchData()
  } catch (error) {
    console.error('Delete failed:', error)
    toast.error('Failed to delete route')
  }
}

onMounted(fetchData)
</script>
