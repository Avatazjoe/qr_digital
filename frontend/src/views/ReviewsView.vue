<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Reviews & Reputation</h1>
      <button @click="fetchData" class="text-sm text-primary hover:underline" :disabled="loading">
        {{ loading ? 'Refreshing...' : 'Refresh' }}
      </button>
    </div>

    <!-- Stats Cards -->
    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-3 gap-6 animate-pulse">
      <div v-for="i in 3" :key="i" class="h-32 bg-gray-100 rounded-xl"></div>
    </div>
    <div v-else class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100 text-center">
        <p class="text-4xl font-bold text-gray-900">{{ aggregateStats.avgRating }}</p>
        <div class="flex justify-center space-x-1 my-2 text-yellow-400 text-xl">
          <span v-for="i in 5" :key="i">{{ i <= Math.round(aggregateStats.avgRating) ? '★' : '☆' }}</span>
        </div>
        <p class="text-sm text-gray-500">Average Rating</p>
      </div>
      <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100 text-center">
        <p class="text-4xl font-bold text-gray-900">{{ aggregateStats.totalReviews }}</p>
        <p class="text-sm text-gray-500 mt-2">Total Reviews</p>
      </div>
      <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100 text-center">
        <p class="text-4xl font-bold text-gray-900">{{ aggregateStats.responseRate }}%</p>
        <p class="text-sm text-gray-500 mt-2">Response Rate</p>
      </div>
    </div>

    <!-- Review List -->
    <div class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <div class="p-6 border-b border-gray-100">
        <h3 class="font-semibold text-gray-800">Recent Feedback</h3>
      </div>
      <div class="divide-y divide-gray-100">
        <div v-for="review in reviews" :key="review.id" class="p-6 hover:bg-gray-50 transition-colors">
          <div class="flex justify-between items-start mb-2">
            <div>
              <span class="text-yellow-400 mr-2">
                <span v-for="i in 5" :key="i">{{ i <= review.rating ? '★' : '☆' }}</span>
              </span>
              <span class="font-medium text-gray-900">{{ review.customer_name }}</span>
            </div>
            <span class="text-xs text-gray-500">{{ formatDate(review.created_at) }}</span>
          </div>
          <p class="text-gray-600 text-sm">{{ review.comment || 'No comment provided.' }}</p>
          <div v-if="!review.is_responded" class="mt-3">
            <button @click="markAsResponded(review.id)" class="text-xs text-primary hover:underline" :disabled="respondingId === review.id">
              {{ respondingId === review.id ? 'Updating...' : 'Mark as responded' }}
            </button>
          </div>
          <div v-else class="mt-3 flex items-center text-xs text-green-600">
            <svg class="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 20 20"><path d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"></path></svg>
            Responded
          </div>
        </div>
        <div v-if="!reviews.length && !loading" class="p-12 text-center text-gray-400">
          No reviews yet. Feedbacks will appear here as customers interact with your rewards.
        </div>
      </div>
    </div>

    <!-- Auto-Ask Settings -->
    <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
      <h3 class="font-semibold text-gray-800 mb-4">Auto-Ask Settings</h3>
      <div v-if="business" class="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
        <div>
          <p class="font-medium text-gray-900">Request reviews after redemption</p>
          <p class="text-sm text-gray-500">Automatically send a push notification asking for a review once a reward is claimed.</p>
        </div>
        <button
          @click="toggleAutoAsk"
          :disabled="toggling"
          class="w-12 h-6 rounded-full relative transition-colors duration-200 ease-in-out focus:outline-none"
          :class="business.auto_ask_enabled ? 'bg-primary' : 'bg-gray-300'"
        >
          <span
            class="absolute top-1 w-4 h-4 bg-white rounded-full shadow transform transition-transform duration-200 ease-in-out"
            :class="business.auto_ask_enabled ? 'translate-x-7' : 'translate-x-1'"
          ></span>
        </button>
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
const toggling = ref(false)
const respondingId = ref(null)
const reviews = ref([])
const business = ref(null)

const aggregateStats = computed(() => {
  if (!reviews.value.length) return { avgRating: '0.0', totalReviews: 0, responseRate: 0 }

  const total = reviews.value.length
  const sum = reviews.value.reduce((acc, r) => acc + r.rating, 0)
  const responded = reviews.value.filter(r => r.is_responded).length

  return {
    avgRating: (sum / total).toFixed(1),
    totalReviews: total,
    responseRate: Math.round((responded / total) * 100)
  }
})

const fetchData = async () => {
  loading.value = true
  try {
    const [reviewsRes, bizRes] = await Promise.all([
      api.getReviews(),
      api.getBusinessProfile()
    ])
    reviews.value = reviewsRes.data.results || reviewsRes.data
    const bizData = bizRes.data.results || bizRes.data
    business.value = Array.isArray(bizData) ? bizData[0] : bizData
  } catch (error) {
    console.error('Failed to fetch reviews data:', error)
    toast.error('Failed to load reviews')
  } finally {
    loading.value = false
  }
}

const toggleAutoAsk = async () => {
  if (!business.value) return
  toggling.value = true
  const newState = !business.value.auto_ask_enabled
  try {
    await api.updateBusinessProfile(business.value.id, { auto_ask_enabled: newState })
    business.value.auto_ask_enabled = newState
    toast.success(`Auto-ask ${newState ? 'enabled' : 'disabled'}`)
  } catch (error) {
    console.error('Failed to update auto-ask setting:', error)
    toast.error('Failed to update setting')
  } finally {
    toggling.value = false
  }
}

const markAsResponded = async (id) => {
  respondingId.value = id
  try {
    await api.markReviewResponded(id)
    const review = reviews.value.find(r => r.id === id)
    if (review) review.is_responded = true
    toast.success('Marked as responded')
  } catch (error) {
    console.error('Failed to mark as responded:', error)
    toast.error('Failed to update review')
  } finally {
    respondingId.value = null
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return 'Recently'
  return new Date(dateStr).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}

onMounted(fetchData)
</script>
