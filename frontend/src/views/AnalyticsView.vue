<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Analytics</h1>
      <button @click="fetchData" class="text-sm text-primary hover:underline" :disabled="loading">
        {{ loading ? 'Refreshing...' : 'Refresh Data' }}
      </button>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Top Interaction Points -->
      <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
        <h3 class="font-semibold text-gray-800 mb-4">Top Interaction Points</h3>
        <div v-if="loading" class="space-y-4 animate-pulse">
          <div v-for="i in 5" :key="i" class="h-10 bg-gray-50 rounded-lg"></div>
        </div>
        <div v-else-if="heatmapData.length" class="space-y-3">
          <div v-for="(point, idx) in heatmapData.slice(0, 5)" :key="idx" class="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
            <div class="flex items-center space-x-3">
              <span class="text-lg">📍</span>
              <span class="text-sm font-medium text-gray-700">Location {{ point.latitude.toFixed(4) }}, {{ point.longitude.toFixed(4) }}</span>
            </div>
            <span class="text-xs font-bold bg-primary/10 text-primary px-2 py-1 rounded-full">{{ point.weight }} interactions</span>
          </div>
        </div>
        <div v-else class="h-64 flex items-center justify-center text-gray-400 border-2 border-dashed border-gray-100 rounded-lg">
          <div class="text-center">
            <p class="text-2xl mb-2">📍</p>
            <p>No location data yet.</p>
          </div>
        </div>
      </div>

      <!-- Redemption Funnel -->
      <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
        <h3 class="font-semibold text-gray-800 mb-4">Redemption Funnel</h3>
        <div v-if="loading" class="space-y-4 animate-pulse">
          <div v-for="i in 3" :key="i" class="h-8 bg-gray-100 rounded-full"></div>
        </div>
        <div v-else class="space-y-4">
          <div v-for="step in funnel" :key="step.label" class="flex items-center">
            <span class="w-24 text-sm text-gray-600">{{ step.label }}</span>
            <div class="flex-1 bg-gray-100 rounded-full h-6 relative overflow-hidden">
              <div class="bg-primary h-full rounded-full flex items-center justify-end pr-2 text-xs text-white font-medium transition-all duration-500" :style="{ width: step.percentage + '%' }">
                {{ step.value }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ROI Card -->
    <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
      <h3 class="font-semibold text-gray-800 mb-4">Campaign ROI</h3>
      <div v-if="loading" class="h-12 w-32 bg-gray-100 rounded animate-pulse"></div>
      <div v-else class="flex items-end space-x-4">
        <span class="text-4xl font-bold text-gray-900">{{ roi }}%</span>
        <span class="text-sm text-green-600 font-medium mb-1">{{ roiChange }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'

const loading = ref(false)
const funnel = ref([])
const heatmapData = ref([])
const roi = ref(0)
const roiChange = ref('')

const fetchData = async () => {
  loading.value = true
  try {
    const [analyticsRes, heatmapRes] = await Promise.all([
      api.getAnalytics(),
      api.getHeatmapData()
    ])
    funnel.value = analyticsRes.data.funnel
    roi.value = analyticsRes.data.roi
    roiChange.value = analyticsRes.data.roi_change
    heatmapData.value = heatmapRes.data.sort((a, b) => b.weight - a.weight)
  } catch (error) {
    console.error('Failed to fetch analytics:', error)
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
</script>
