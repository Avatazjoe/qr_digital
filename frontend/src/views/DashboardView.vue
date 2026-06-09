<template>
  <div class="space-y-8">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Dashboard Overview</h1>
      <div class="flex items-center space-x-4">
        <span v-if="loading" class="text-xs text-gray-400 animate-pulse">Updating...</span>
        <button @click="fetchData" class="text-sm text-primary hover:underline" :disabled="loading">
          Refresh Data
        </button>
      </div>
    </div>

    <!-- Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      <StatCard title="Active Campaigns" :value="stats.active_campaigns" change="+2 this week" color="blue" />
      <StatCard title="Redemptions Today" :value="stats.redemptions_today" change="+18% vs yesterday" color="green" />
      <StatCard title="Foot Traffic" :value="stats.foot_traffic.toLocaleString()" change="unique visitors today" color="purple" />
      <StatCard title="Redemption Rate" :value="stats.redemption_rate + '%'" change="+5% this month" color="orange" />
    </div>

    <!-- Charts -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div class="lg:col-span-2 bg-white p-6 rounded-xl shadow-sm border border-gray-100">
        <h3 class="font-semibold text-gray-800 mb-4">Revenue Attribution (Last 7 Days)</h3>
        <div v-if="stats.revenue_attribution && stats.revenue_attribution.length" class="h-64 flex items-end space-x-2">
          <!-- FIXED: dynamic max value for scaling -->
          <div v-for="day in stats.revenue_attribution" :key="day.day" class="flex-1 flex flex-col items-center space-y-1">
            <div class="w-full flex flex-col justify-end h-48 space-y-1">
              <div class="bg-primary rounded-t w-full" :style="{ height: getBarHeight(day.campaign) + '%' }"></div>
              <div class="bg-gray-300 rounded-b w-full" :style="{ height: getBarHeight(day.organic) + '%' }"></div>
            </div>
            <span class="text-xs text-gray-500">{{ day.day }}</span>
          </div>
        </div>
        <div v-else class="h-64 flex items-center justify-center text-gray-400">
          No attribution data available
        </div>
        <div class="flex justify-center space-x-4 mt-4 text-sm">
          <span class="flex items-center"><span class="w-3 h-3 bg-primary rounded-full mr-2"></span>Campaign</span>
          <span class="flex items-center"><span class="w-3 h-3 bg-gray-300 rounded-full mr-2"></span>Organic</span>
        </div>
      </div>

      <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
        <h3 class="font-semibold text-gray-800 mb-4">Live Interactions</h3>
        <div class="space-y-4">
          <TransitionGroup name="list">
            <div v-for="interaction in recentInteractions" :key="interaction.id" class="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
              <div class="flex flex-col">
                <span class="text-sm font-medium text-blue-800">{{ interaction.campaign_name || 'General Scan' }}</span>
                <span class="text-[10px] text-blue-600 uppercase">{{ interaction.interaction_type }}</span>
              </div>
              <span class="text-xs bg-blue-200 text-blue-800 px-2 py-1 rounded-full">{{ formatTime(interaction.timestamp) }}</span>
            </div>
          </TransitionGroup>
          <div v-if="!recentInteractions.length" class="text-sm text-gray-400 text-center py-8">
            Waiting for activity...
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Redemptions -->
    <div class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <div class="p-6 border-b border-gray-100 flex justify-between items-center">
        <h3 class="font-semibold text-gray-800">Recent Redemptions</h3>
        <router-link to="/customers" class="text-sm text-primary hover:underline">View all →</router-link>
      </div>
      <table class="w-full text-left">
        <thead class="bg-gray-50 text-gray-600 text-sm">
          <tr>
            <th class="p-4 font-medium">User</th>
            <th class="p-4 font-medium">Reward</th>
            <th class="p-4 font-medium">Campaign</th>
            <th class="p-4 font-medium">Time</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-100 text-sm">
          <tr v-for="redemption in recentRedemptions" :key="redemption.id">
            <td class="p-4 font-medium text-gray-900">{{ redemption.customer_user_id }}</td>
            <td class="p-4 text-gray-600">{{ redemption.reward_name }}</td>
            <td class="p-4 text-gray-600">{{ redemption.campaign_name || 'Direct' }}</td>
            <td class="p-4 text-gray-500">{{ formatTime(redemption.timestamp) }}</td>
          </tr>
          <tr v-if="!recentRedemptions.length">
            <td colspan="4" class="p-8 text-center text-gray-400">No recent redemptions found</td>
          </tr>
        </tbody>
       </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import StatCard from '../components/StatCard.vue'
import api from '../services/api'

const loading = ref(false)
const stats = ref({
  active_campaigns: 0,
  redemptions_today: 0,
  foot_traffic: 0,
  redemption_rate: 0,
  revenue_attribution: []
})

const recentRedemptions = ref([])
const recentInteractions = ref([])
let refreshInterval = null

// FIXED: dynamic scaling – find max value across all bars
const maxValue = computed(() => {
  if (!stats.value.revenue_attribution.length) return 1
  const allValues = stats.value.revenue_attribution.flatMap(day => [day.campaign, day.organic])
  return Math.max(...allValues, 1)
})

const getBarHeight = (value) => {
  return (value / maxValue.value) * 100
}

const formatTime = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

const fetchData = async () => {
  loading.value = true
  try {
    const [statsRes, redemptionsRes, interactionsRes] = await Promise.all([
      api.getStats(),
      api.getRedemptions(),
      api.getInteractions()
    ])

    stats.value = statsRes.data
    recentRedemptions.value = (redemptionsRes.data.results || redemptionsRes.data).slice(0, 5)
    recentInteractions.value = (interactionsRes.data.results || interactionsRes.data).slice(0, 5)
  } catch (error) {
    console.error('Failed to fetch dashboard data:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
  refreshInterval = setInterval(fetchData, 30000)
})

onUnmounted(() => {
  if (refreshInterval) clearInterval(refreshInterval)
})
</script>

<style scoped>
.list-enter-active,
.list-leave-active {
  transition: all 0.5s ease;
}
.list-enter-from,
.list-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>