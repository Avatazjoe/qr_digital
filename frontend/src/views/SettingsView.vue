<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-bold text-gray-900">Settings</h1>

    <!-- Business Profile -->
    <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
      <h3 class="font-semibold text-gray-800 mb-4">Business Profile</h3>
      <form v-if="business" @submit.prevent="handleSaveProfile" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <!-- Logo Section -->
        <div class="col-span-full flex items-center space-x-6 mb-4">
          <div class="relative group">
            <div class="w-24 h-24 rounded-lg bg-gray-100 flex items-center justify-center overflow-hidden border border-gray-200">
              <img v-if="business.logo" :src="business.logo" class="w-full h-full object-cover" />
              <span v-else class="text-3xl text-gray-400">🏢</span>
            </div>
            <label class="absolute inset-0 flex items-center justify-center bg-black/40 text-white text-xs opacity-0 group-hover:opacity-100 cursor-pointer transition-opacity rounded-lg">
              Change
              <input type="file" class="hidden" @change="handleLogoUpload" accept="image/*" />
            </label>
          </div>
          <div>
            <h4 class="font-medium text-gray-900">Business Logo</h4>
            <p class="text-xs text-gray-500 mt-1">Recommended: 512x512px SVG or PNG</p>
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Business Name</label>
          <input v-model="business.name" type="text" class="w-full p-3 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary/20 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Address</label>
          <input v-model="business.address" type="text" class="w-full p-3 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary/20 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Website</label>
          <input v-model="business.website" type="url" placeholder="https://..." class="w-full p-3 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary/20 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Phone Number</label>
          <input v-model="business.phone_number" type="tel" class="w-full p-3 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary/20 outline-none" />
        </div>
        <div class="col-span-full">
          <label class="block text-sm font-medium text-gray-700 mb-1">Description</label>
          <textarea v-model="business.description" rows="3" class="w-full p-3 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary/20 outline-none" placeholder="Describe your business..."></textarea>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Brand Color</label>
          <div class="flex items-center space-x-3">
            <input v-model="business.primary_color" type="color" class="w-12 h-12 rounded border border-gray-200 p-1 cursor-pointer" />
            <input v-model="business.primary_color" type="text" class="flex-1 p-3 border border-gray-200 rounded-lg outline-none font-mono text-sm" />
          </div>
        </div>

        <div class="md:col-span-2 pt-4">
          <button type="submit" :disabled="saving" class="px-6 py-2 bg-primary text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors">
            {{ saving ? 'Saving...' : 'Save Profile' }}
          </button>
        </div>
      </form>
      <div v-else class="animate-pulse space-y-4 p-4">
        <div class="h-20 bg-gray-50 rounded-lg w-full"></div>
        <div class="grid grid-cols-2 gap-4">
          <div class="h-10 bg-gray-50 rounded-lg"></div>
          <div class="h-10 bg-gray-50 rounded-lg"></div>
        </div>
      </div>
    </div>

    <!-- Team -->
    <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
      <div class="flex justify-between items-center mb-4">
        <h3 class="font-semibold text-gray-800">Team Management</h3>
        <button @click="showInviteModal = true" class="text-sm text-primary hover:underline">+ Add Member</button>
      </div>
      <div class="space-y-3">
        <!-- Team Skeleton -->
        <div v-if="loading && !team.length" class="space-y-3">
          <div v-for="i in 2" :key="i" class="flex items-center justify-between p-3 bg-gray-50 rounded-lg animate-pulse">
            <div class="flex items-center space-x-3">
              <div class="w-8 h-8 rounded-full bg-gray-200"></div>
              <div class="flex flex-col space-y-2">
                <div class="h-3 w-32 bg-gray-200 rounded"></div>
                <div class="h-2 w-20 bg-gray-200 rounded"></div>
              </div>
            </div>
            <div class="h-4 w-12 bg-gray-200 rounded"></div>
          </div>
        </div>

        <div v-else v-for="member in team" :key="member.id" class="flex items-center justify-between p-3 bg-gray-50 rounded-lg group">
          <div class="flex items-center space-x-3">
            <div class="w-8 h-8 rounded-full bg-primary/10 text-primary flex items-center justify-center font-bold text-xs uppercase">
              {{ member.username?.substring(0, 2) || '??' }}
            </div>
            <div class="flex flex-col">
              <span class="text-sm font-medium text-gray-900">{{ member.user_email }}</span>
              <span class="text-[10px] text-gray-500 uppercase tracking-wider">{{ member.role }}</span>
            </div>
          </div>
          <button v-if="member.role !== 'Owner'" @click="removeMember(member.id)" class="text-gray-400 hover:text-red-500 opacity-0 group-hover:opacity-100 transition-opacity">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
          </button>
        </div>
        <div v-if="!team.length && !loading" class="text-center py-4 text-gray-400 text-sm">
          No team members found.
        </div>
      </div>
    </div>

    <!-- API Access -->
    <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
      <h3 class="font-semibold text-gray-800 mb-4">Integrations & API</h3>
      <div v-if="business" class="space-y-4">
        <div class="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
          <div class="flex-1 mr-4">
            <p class="text-xs font-medium text-gray-500 uppercase tracking-wider mb-2">Private API Key</p>
            <code class="block w-full p-2 bg-white border border-gray-200 rounded text-sm text-gray-600 break-all font-mono">
              {{ showApiKey ? business.api_key : '••••••••-••••-••••-••••-••••••••••••' }}
            </code>
          </div>
          <div class="flex flex-col space-y-2">
            <button @click="showApiKey = !showApiKey" class="text-xs text-primary hover:underline px-2 text-right">
              {{ showApiKey ? 'Hide Key' : 'Reveal Key' }}
            </button>
            <button @click="handleRegenerateKey" :disabled="regenerating" class="px-4 py-2 border border-gray-200 text-gray-700 rounded-lg text-xs hover:bg-gray-50 disabled:opacity-50 transition-colors">
              {{ regenerating ? 'Wait...' : 'Rotate Key' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Invite Modal -->
    <div v-if="showInviteModal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div class="bg-white rounded-xl shadow-xl max-w-md w-full p-6 space-y-6">
        <div class="flex justify-between items-center border-b border-gray-100 pb-4">
          <h2 class="text-xl font-bold">Invite Team Member</h2>
          <button @click="showInviteModal = false" class="text-gray-400 hover:text-gray-600">✕</button>
        </div>
        <form @submit.prevent="handleInviteMember" class="space-y-4">
          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Email Address</label>
            <input v-model="inviteForm.email" type="email" placeholder="staff@business.com" required class="w-full p-3 border border-gray-200 rounded-lg outline-none focus:ring-2 focus:ring-primary/20" />
          </div>
          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1 uppercase">Access Level</label>
            <select v-model="inviteForm.role" class="w-full p-3 border border-gray-200 rounded-lg outline-none">
              <option value="Editor">Editor (Full access to content)</option>
              <option value="Viewer">Viewer (Read-only)</option>
            </select>
          </div>
          <div class="flex space-x-3 pt-6 border-t border-gray-100">
            <button type="button" @click="showInviteModal = false" class="flex-1 p-3 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">Cancel</button>
            <button type="submit" :disabled="inviting" class="flex-1 p-3 bg-primary text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors">
              {{ inviting ? 'Inviting...' : 'Send Invitation' }}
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
const business = ref(null)
const team = ref([])
const loading = ref(false)
const saving = ref(false)
const inviting = ref(false)
const regenerating = ref(false)
const showApiKey = ref(false)
const showInviteModal = ref(false)

const inviteForm = ref({
  email: '',
  role: 'Viewer'
})

const fetchData = async () => {
  loading.value = true
  try {
    const [bizRes, teamRes] = await Promise.all([
      api.getBusinessProfile(),
      api.getTeamMembers()
    ])
    // Handle DRF pagination results if present
    const bizData = bizRes.data.results || bizRes.data
    business.value = Array.isArray(bizData) ? bizData[0] : bizData

    team.value = teamRes.data.results || teamRes.data
  } catch (error) {
    console.error('Failed to fetch settings:', error)
    toast.error('Failed to load settings')
  } finally {
    loading.value = false
  }
}

const handleSaveProfile = async () => {
  if (!business.value) return
  saving.value = true
  try {
    const { id, name, address, website, phone_number, description, primary_color, auto_ask_enabled } = business.value
    await api.updateBusinessProfile(id, { name, address, website, phone_number, description, primary_color, auto_ask_enabled })
    toast.success('Settings updated successfully!')
  } catch (error) {
    console.error('Update failed:', error)
    toast.error('Error saving settings.')
  } finally {
    saving.value = false
  }
}

const handleLogoUpload = async (event) => {
  const file = event.target.files[0]
  if (!file || !business.value) return

  const formData = new FormData()
  formData.append('logo', file)

  try {
    await api.updateBusinessProfile(business.value.id, formData)
    toast.success('Logo uploaded successfully!')
    await fetchData() // Refresh to get the new logo URL
  } catch (error) {
    console.error('Logo upload failed:', error)
    toast.error('Failed to upload logo.')
  }
}

const handleInviteMember = async () => {
  inviting.value = true
  try {
    await api.inviteTeamMember(inviteForm.value)
    toast.success('Team member invited!')
    showInviteModal.value = false
    inviteForm.value = { email: '', role: 'Viewer' }
    await fetchData()
  } catch (error) {
    console.error('Invite failed:', error)
    toast.error('Failed to invite member. Ensure the email is correct.')
  } finally {
    inviting.value = false
  }
}

const removeMember = async (id) => {
  if (!confirm('Remove this team member? they will lose access immediately.')) return
  try {
    await api.deleteTeamMember(id)
    toast.success('Member removed')
    await fetchData()
  } catch (error) {
    console.error('Removal failed:', error)
    toast.error('Failed to remove team member')
  }
}

const handleRegenerateKey = async () => {
  if (!business.value || !confirm('Rotate API Key? This cannot be undone.')) return
  regenerating.value = true
  try {
    const response = await api.regenerateApiKey(business.value.id)
    business.value.api_key = response.data.api_key
    showApiKey.value = true
    toast.success('API Key rotated successfully')
  } catch (error) {
    console.error('Key rotation failed:', error)
    toast.error('Failed to rotate API key')
  } finally {
    regenerating.value = false
  }
}

onMounted(fetchData)
</script>
