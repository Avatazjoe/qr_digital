<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Loyalty Programs</h1>
      <button @click="showCreateModal = true" class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-blue-700 transition-colors shadow-sm">New Program</button>
    </div>

    <div class="flex space-x-2 border-b border-gray-200 overflow-x-auto">
      <button v-for="tab in tabs" :key="tab" @click="activeTab = tab"
        class="px-4 py-2 text-sm font-medium border-b-2 whitespace-nowrap transition-colors"
        :class="activeTab === tab ? 'border-primary text-primary' : 'border-transparent text-gray-500 hover:text-gray-700'">
        {{ tab }}
      </button>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-pulse">
      <div v-for="i in 3" :key="i" class="bg-gray-100 h-48 rounded-xl border border-gray-200"></div>
    </div>

    <!-- Programs Grid -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-for="program in filteredPrograms" :key="program.id" class="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex flex-col group relative">
        <div class="flex justify-between items-start mb-2">
          <h3 class="font-semibold text-gray-900">{{ program.name }}</h3>
          <span class="px-2 py-1 text-[10px] uppercase font-bold rounded-full bg-primary/10 text-primary">{{ program.program_type }}</span>
        </div>
        <p class="text-sm text-gray-600 mb-4">{{ program.reward_description }}</p>

        <!-- Stamp Visualization -->
        <div v-if="program.program_type === 'stamps'" class="flex flex-wrap gap-1 mb-4">
          <div v-for="i in program.target_stamps" :key="i"
            class="w-6 h-6 rounded-full border-2 border-primary flex items-center justify-center text-[10px] transition-colors"
            :class="i <= 3 ? 'bg-primary text-white' : 'text-primary'">
            {{ i <= 3 ? '✓' : i }}
          </div>
        </div>

        <!-- Cashback/Membership labels -->
        <div v-else-if="program.program_type === 'cashback'" class="mb-4">
          <span class="text-2xl font-bold text-green-600">{{ program.cashback_percentage }}%</span>
          <span class="text-xs text-gray-500 ml-2">Cashback reward</span>
        </div>

        <div class="mt-auto pt-4 border-t border-gray-50 flex justify-between items-center">
          <p class="text-xs text-gray-500">
            {{ program.enrolled_users || 0 }} users enrolled · {{ program.completion_rate || 0 }}% completion
          </p>
          <button @click="deleteProgram(program.id)" class="text-gray-300 hover:text-red-500 transition-colors opacity-0 group-hover:opacity-100">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
          </button>
        </div>
      </div>

      <div v-if="!filteredPrograms.length" class="col-span-full py-12 text-center text-gray-400">
        No {{ activeTab.toLowerCase() }} programs found.
      </div>
    </div>

    <!-- Create Modal -->
    <div v-if="showCreateModal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div class="bg-white rounded-xl shadow-xl max-w-lg w-full p-6 space-y-6 max-h-[90vh] overflow-y-auto">
        <div class="flex justify-between items-center border-b border-gray-100 pb-4">
          <h2 class="text-xl font-bold">New Loyalty Program</h2>
          <button @click="showCreateModal = false" class="text-gray-400 hover:text-gray-600">✕</button>
        </div>
        <form @submit.prevent="handleCreateProgram" class="space-y-4">
          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Program Name</label>
            <input v-model="form.name" type="text" placeholder="e.g., Summer Coffee Card" required class="w-full p-3 border border-gray-200 rounded-lg outline-none focus:ring-2 focus:ring-primary/20" />
          </div>

          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Type</label>
            <select v-model="form.program_type" class="w-full p-3 border border-gray-200 rounded-lg outline-none bg-white">
              <option value="stamps">Stamps Card</option>
              <option value="cashback">Cashback</option>
              <option value="coupons">Coupons</option>
              <option value="membership">Membership</option>
              <option value="multipass">Multipass</option>
            </select>
          </div>

          <div v-if="form.program_type === 'stamps'">
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Target Stamps</label>
            <input v-model="form.target_stamps" type="number" min="1" class="w-full p-3 border border-gray-200 rounded-lg outline-none" />
          </div>

          <div v-if="form.program_type === 'cashback'">
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Cashback %</label>
            <input v-model="form.cashback_percentage" type="number" step="0.1" min="0" class="w-full p-3 border border-gray-200 rounded-lg outline-none" />
          </div>

          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Reward Description</label>
            <textarea v-model="form.reward_description" placeholder="e.g., Get a free latte after 5 stamps" rows="2" required class="w-full p-3 border border-gray-200 rounded-lg outline-none focus:ring-2 focus:ring-primary/20"></textarea>
          </div>

          <div class="flex space-x-3 pt-6 border-t border-gray-100">
            <button type="button" @click="showCreateModal = false" class="flex-1 p-3 text-sm font-medium border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">Cancel</button>
            <button type="submit" :disabled="creating" class="flex-1 p-3 text-sm font-medium bg-primary text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors">
              {{ creating ? 'Creating...' : 'Create Program' }}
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
const programs = ref([])
const activeTab = ref('Stamps')
const showCreateModal = ref(false)

const tabs = ['Stamps', 'Coupons', 'Cashback', 'Memberships', 'Multipass', 'Rewards Catalog']

const form = ref({
  name: '',
  program_type: 'stamps',
  target_stamps: 5,
  reward_description: '',
  cashback_percentage: 0,
  is_active: true
})

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.getLoyaltyPrograms()
    programs.value = response.data.results || response.data
  } catch (error) {
    console.error('Failed to fetch loyalty programs:', error)
    toast.error('Failed to load loyalty programs')
  } finally {
    loading.value = false
  }
}

const handleCreateProgram = async () => {
  creating.value = true
  try {
    await api.createLoyaltyProgram(form.value)
    toast.success('Loyalty program created!')
    showCreateModal.value = false
    form.value = { name: '', program_type: 'stamps', target_stamps: 5, reward_description: '', cashback_percentage: 0, is_active: true }
    await fetchData()
  } catch (error) {
    console.error('Failed to create program:', error)
    toast.error('Error creating loyalty program.')
  } finally {
    creating.value = false
  }
}

const deleteProgram = async (id) => {
  if (!confirm('Are you sure you want to delete this program?')) return
  try {
    await api.deleteLoyaltyProgram(id)
    toast.success('Program deleted')
    await fetchData()
  } catch (error) {
    console.error('Delete failed:', error)
    toast.error('Failed to delete program')
  }
}

const filteredPrograms = computed(() => {
  const tab = activeTab.value.toLowerCase()
  // Mapping 'Memberships' tab to 'membership' type
  const mapping = { 'memberships': 'membership', 'stamps': 'stamps', 'coupons': 'coupons', 'cashback': 'cashback', 'multipass': 'multipass' }
  const targetType = mapping[tab] || tab
  return programs.value.filter(p => p.program_type === targetType)
})

onMounted(fetchData)
</script>
