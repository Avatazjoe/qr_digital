<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Customers</h1>
      <div class="flex space-x-2">
        <select v-model="selectedSegment" class="px-4 py-2 border border-gray-200 rounded-lg text-sm bg-white outline-none focus:ring-2 focus:ring-primary/20">
          <option value="all">All Segments</option>
          <option value="gold">Gold</option>
          <option value="silver">Silver</option>
          <option value="new">New</option>
        </select>
        <button @click="fetchData" class="p-2 text-gray-400 hover:text-primary transition-colors" title="Refresh">
          <svg class="w-5 h-5" :class="{ 'animate-spin': loading }" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path></svg>
        </button>
      </div>
    </div>

    <!-- Stats Overview -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div class="bg-white p-4 rounded-xl border border-gray-100 shadow-sm">
        <p class="text-xs text-gray-500 uppercase font-bold tracking-wider">Total Customers</p>
        <p class="text-2xl font-bold text-gray-900 mt-1">{{ customers.length }}</p>
      </div>
      <div class="bg-white p-4 rounded-xl border border-gray-100 shadow-sm">
        <p class="text-xs text-gray-500 uppercase font-bold tracking-wider">Total Visits</p>
        <p class="text-2xl font-bold text-gray-900 mt-1">{{ totalVisits }}</p>
      </div>
      <div class="bg-white p-4 rounded-xl border border-gray-100 shadow-sm">
        <p class="text-xs text-gray-500 uppercase font-bold tracking-wider">Total Spent</p>
        <p class="text-2xl font-bold text-green-600 mt-1">€{{ totalSpent.toLocaleString() }}</p>
      </div>
    </div>

    <div v-if="loading && !customers.length" class="bg-white rounded-xl shadow-sm border border-gray-100 p-12 text-center">
      <div class="animate-spin inline-block w-8 h-8 border-4 border-primary border-t-transparent rounded-full mb-4"></div>
      <p class="text-gray-500">Retrieving customer directory...</p>
    </div>

    <div v-else class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-left">
          <thead class="bg-gray-50 text-gray-600 text-sm border-b border-gray-100">
            <tr>
              <th class="p-4 font-medium">User ID</th>
              <th class="p-4 font-medium text-center">Visits</th>
              <th class="p-4 font-medium text-center">Points</th>
              <th class="p-4 font-medium text-right">Total Spent</th>
              <th class="p-4 font-medium">Last Seen</th>
              <th class="p-4 font-medium">Segment</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100 text-sm">
            <tr v-for="customer in filteredCustomers" :key="customer.user_id" class="hover:bg-gray-50 transition-colors">
              <td class="p-4 font-medium text-gray-900 font-mono">{{ customer.user_id }}</td>
              <td class="p-4 text-gray-600 text-center">{{ customer.visits }}</td>
              <td class="p-4 text-gray-600 text-center">{{ customer.points.toLocaleString() }}</td>
              <td class="p-4 text-gray-900 text-right font-semibold">€{{ customer.total_spent || '0.00' }}</td>
              <td class="p-4 text-gray-500">{{ formatDate(customer.last_seen) }}</td>
              <td class="p-4">
                <span class="px-2 py-1 text-[10px] font-bold rounded-full capitalize" :class="segmentClass(customer.segment)">{{ customer.segment }}</span>
              </td>
            </tr>
            <tr v-if="!filteredCustomers.length">
              <td colspan="6" class="p-12 text-center text-gray-400">
                <div class="flex flex-col items-center">
                  <span class="text-3xl mb-2">👥</span>
                  <p>No customers found matching your criteria.</p>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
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
const customers = ref([])
const selectedSegment = ref('all')

const totalVisits = computed(() => customers.value.reduce((acc, c) => acc + (c.visits || 0), 0))
const totalSpent = computed(() => customers.value.reduce((acc, c) => acc + parseFloat(c.total_spent || 0), 0))

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.getCustomers()
    // Handle DRF pagination results
    customers.value = response.data.results || response.data
  } catch (error) {
    console.error('Failed to fetch customers:', error)
    toast.error('Failed to load customer data')
  } finally {
    loading.value = false
  }
}

const filteredCustomers = computed(() => {
  if (selectedSegment.value === 'all') return customers.value
  return customers.value.filter(c => c.segment.toLowerCase() === selectedSegment.value.toLowerCase())
})

const segmentClass = (segment) => {
  const s = segment?.toLowerCase()
  if (s === 'gold') return 'bg-yellow-100 text-yellow-800'
  if (s === 'silver') return 'bg-blue-100 text-blue-800'
  return 'bg-gray-100 text-gray-800'
}

const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A'
  const date = new Date(dateStr)
  return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

onMounted(fetchData)
</script>
