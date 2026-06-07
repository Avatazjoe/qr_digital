<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-900">Asset Library</h1>
      <label class="px-4 py-2 bg-primary text-white rounded-lg cursor-pointer hover:bg-blue-700 transition-colors shadow-sm">
        Upload Asset
        <input type="file" class="hidden" @change="handleFileUpload" :disabled="uploading" />
      </label>
    </div>

    <div v-if="loading" class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-6 animate-pulse">
      <div v-for="i in 5" :key="i" class="bg-gray-100 h-40 rounded-xl border border-gray-200"></div>
    </div>

    <div v-else class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-6">
      <div v-for="asset in assets" :key="asset.id" class="bg-white p-4 rounded-xl shadow-sm border border-gray-100 flex flex-col items-center text-center group relative">
        <div class="text-4xl mb-3">{{ asset.icon || '📦' }}</div>
        <h3 class="text-sm font-medium text-gray-900 truncate w-full" :title="asset.name">{{ asset.name }}</h3>
        <p class="text-xs text-gray-500 mt-1">{{ asset.file_size_mb }} MB</p>

        <!-- Delete Button -->
        <button @click="handleDeleteAsset(asset.id)" class="absolute top-2 right-2 p-1 bg-red-50 text-red-600 rounded-full opacity-0 group-hover:opacity-100 transition-opacity hover:bg-red-100">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
        </button>
      </div>

      <label class="bg-gray-50 p-4 rounded-xl border-2 border-dashed border-gray-200 flex flex-col items-center justify-center text-center cursor-pointer hover:bg-gray-100 transition-colors group">
        <div class="text-4xl mb-3 text-gray-400 group-hover:scale-110 transition-transform">{{ uploading ? '⏳' : '➕' }}</div>
        <h3 class="text-sm font-medium text-gray-500">{{ uploading ? 'Uploading...' : 'Add new' }}</h3>
        <input type="file" class="hidden" @change="handleFileUpload" :disabled="uploading" />
      </label>
    </div>

    <div v-if="!assets.length && !loading" class="text-center py-20 bg-white rounded-xl border border-gray-100">
      <p class="text-gray-400">No assets in your library. Upload GLB models or images to get started.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'
import { useToast } from '../composables/useToast'

const toast = useToast()
const loading = ref(false)
const uploading = ref(false)
const assets = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.getAssets()
    assets.value = response.data.results || response.data
  } catch (error) {
    console.error('Failed to fetch assets:', error)
    toast.error('Failed to load assets')
  } finally {
    loading.value = false
  }
}

const handleFileUpload = async (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  uploading.value = true
  const formData = new FormData()
  formData.append('file', file)
  formData.append('name', file.name)
  formData.append('file_type', file.type)

  // Derive icon from extension
  const ext = file.name.split('.').pop().toLowerCase()
  let icon = '📄'
  if (['glb', 'gltf'].includes(ext)) icon = '🏆'
  if (['png', 'jpg', 'jpeg', 'svg'].includes(ext)) icon = '🖼️'
  formData.append('icon', icon)

  try {
    await api.uploadAsset(formData)
    toast.success('Asset uploaded successfully!')
    await fetchData()
  } catch (error) {
    console.error('Upload failed:', error)
    toast.error('Failed to upload asset. Ensure size is < 5MB.')
  } finally {
    uploading.value = false
    event.target.value = '' // Reset input
  }
}

const handleDeleteAsset = async (id) => {
  if (!confirm('Are you sure you want to delete this asset?')) return
  try {
    await api.deleteAsset(id)
    toast.success('Asset deleted')
    await fetchData()
  } catch (error) {
    console.error('Delete failed:', error)
    toast.error('Failed to delete asset')
  }
}

onMounted(fetchData)
</script>
