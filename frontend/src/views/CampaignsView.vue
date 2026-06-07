<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Campaigns</h1>
      <button @click="showCreateModal = true" class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-blue-700 transition-colors shadow-sm">New Campaign</button>
    </div>

    <!-- Tabs -->
    <div class="flex space-x-2 border-b border-gray-200">
      <button v-for="tab in tabs" :key="tab.id" @click="activeTab = tab.id"
        class="px-4 py-2 text-sm font-medium border-b-2 transition-colors"
        :class="activeTab === tab.id ? 'border-primary text-primary' : 'border-transparent text-gray-500 hover:text-gray-700'">
        {{ tab.name }} ({{ getTabCount(tab.id) }})
      </button>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-pulse">
      <div v-for="i in 3" :key="i" class="bg-gray-100 h-48 rounded-xl border border-gray-200"></div>
    </div>

    <!-- Campaign Grid -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-for="campaign in filteredCampaigns" :key="campaign.id" class="bg-white p-6 rounded-xl shadow-sm border border-gray-100 group relative flex flex-col">
        <div class="flex justify-between items-start mb-4">
          <h3 class="font-semibold text-gray-900">{{ campaign.name }}</h3>
          <span class="px-2 py-1 text-[10px] uppercase font-bold rounded-full" :class="statusClass(campaign.status)">{{ campaign.status }}</span>
        </div>
        <p class="text-sm text-gray-600 mb-4 line-clamp-2">{{ campaign.description }}</p>
        <div class="flex justify-between text-xs text-gray-500 mb-2">
          <span>{{ campaign.current_claims }} / {{ campaign.target_claims }} claims</span>
          <span>Expires {{ formatDate(campaign.expires_at) }}</span>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-1.5 mb-4">
          <div class="bg-primary h-1.5 rounded-full transition-all duration-500" :style="{ width: (campaign.current_claims / campaign.target_claims * 100) + '%' }"></div>
        </div>

        <div class="mt-auto pt-4 border-t border-gray-50 flex justify-between items-center">
          <div class="flex flex-col">
            <span class="text-[10px] text-gray-400 uppercase font-semibold">{{ campaign.campaign_type }}</span>
            <span class="text-[10px] text-green-600 font-bold">€{{ campaign.reward_value }} reward</span>
          </div>
          <div class="flex space-x-2 opacity-0 group-hover:opacity-100 transition-opacity">
            <button @click="handleDeleteCampaign(campaign.id)" class="p-1 text-gray-400 hover:text-red-600 transition-colors">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
            </button>
          </div>
        </div>
      </div>
      <div v-if="!filteredCampaigns.length" class="col-span-full py-12 text-center text-gray-400">
        No campaigns found in this category.
      </div>
    </div>

    <!-- Create Modal -->
    <div v-if="showCreateModal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div class="bg-white rounded-xl shadow-xl max-w-lg w-full p-6 space-y-6 max-h-[90vh] overflow-y-auto">
        <div class="flex justify-between items-center border-b border-gray-100 pb-4">
          <h2 class="text-xl font-bold">New Campaign</h2>
          <button @click="showCreateModal = false" class="text-gray-400 hover:text-gray-600">✕</button>
        </div>
        <form @submit.prevent="handleCreateCampaign" class="space-y-4">
          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Campaign Name</label>
            <input v-model="form.name" type="text" placeholder="e.g., Happy Hour rewards" required class="w-full p-3 border border-gray-200 rounded-lg outline-none focus:ring-2 focus:ring-primary/20" />
          </div>
          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Description</label>
            <textarea v-model="form.description" placeholder="What is this campaign about?" rows="3" required class="w-full p-3 border border-gray-200 rounded-lg outline-none focus:ring-2 focus:ring-primary/20"></textarea>
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Type</label>
              <select v-model="form.campaign_type" class="w-full p-3 border border-gray-200 rounded-lg outline-none bg-white">
                <option value="geolocated">Geolocated</option>
                <option value="event">Event</option>
                <option value="route">Route</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Target Claims</label>
              <input v-model="form.target_claims" type="number" min="1" required class="w-full p-3 border border-gray-200 rounded-lg outline-none" />
            </div>
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Reward Value (€)</label>
              <input v-model="form.reward_value" type="number" step="0.01" min="0" required class="w-full p-3 border border-gray-200 rounded-lg outline-none" />
            </div>
            <div>
              <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Expires At</label>
              <input v-model="form.expires_at" type="datetime-local" required class="w-full p-3 border border-gray-200 rounded-lg outline-none" />
            </div>
          </div>
          <div class="flex space-x-3 pt-6 border-t border-gray-100">
            <button type="button" @click="showCreateModal = false" class="flex-1 p-3 text-sm font-medium border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">Cancel</button>
            <button type="submit" :disabled="creating" class="flex-1 p-3 text-sm font-medium bg-primary text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors">
              {{ creating ? 'Creating...' : 'Create Campaign' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../services/api'
import { useToast } from '../composables/useToast'

const toast = useToast()
const loading = ref(false)
const creating = ref(false)
const campaigns = ref([])
const activeTab = ref('all')
const showCreateModal = ref(false)

const form = ref({
  name: '',
  description: '',
  campaign_type: 'geolocated',
  target_claims: 100,
  reward_value: 0.00,
  expires_at: '',
  status: 'active'
})

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.getCampaigns()
    campaigns.value = response.data.results || response.data
  } catch (error) {
    console.error('Failed to fetch campaigns:', error)
    toast.error('Failed to load campaigns')
  } finally {
    loading.value = false
  }
}

const handleCreateCampaign = async () => {
  creating.value = true
  try {
    await api.createCampaign(form.value)
    toast.success('Campaign created successfully!')
    showCreateModal.value = false
    form.value = { name: '', description: '', campaign_type: 'geolocated', target_claims: 100, reward_value: 0.00, expires_at: '', status: 'active' }
    await fetchData()
  } catch (error) {
    console.error('Failed to create campaign:', error)
    toast.error('Error creating campaign. Please check all fields.')
  } finally {
    creating.value = false
  }
}

const handleDeleteCampaign = async (id) => {
  if (!confirm('Are you sure you want to delete this campaign? This cannot be undone.')) return
  try {
    await api.deleteCampaign(id)
    toast.success('Campaign deleted')
    await fetchData()
  } catch (error) {
    console.error('Delete failed:', error)
    toast.error('Error deleting campaign.')
  }
}

const getTabCount = (tabId) => {
  if (tabId === 'all') return campaigns.value.length
  return campaigns.value.filter(c => c.status === tabId).length
}

const filteredCampaigns = computed(() => {
  if (activeTab.value === 'all') return campaigns.value
  return campaigns.value.filter(c => c.status === activeTab.value)
})

const statusClass = (status) => {
  if (status === 'active') return 'bg-green-100 text-green-800'
  if (status === 'draft') return 'bg-gray-100 text-gray-800'
  return 'bg-red-100 text-red-800'
}

const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).toLocaleDateString()
}

onMounted(fetchData)
</script>
