<template>
  <div class="flex h-screen bg-gray-50">
    <!-- Sidebar -->
    <aside class="w-64 bg-white border-r border-gray-200 flex flex-col">
      <div class="p-6 border-b border-gray-200">
        <h1 class="text-xl font-bold text-primary">qrevents Digital</h1>
        <p class="text-xs text-gray-500 mt-1">v1.0.0 · Lavapiés</p>
      </div>
      <nav class="flex-1 p-4 space-y-1 overflow-y-auto">
        <router-link v-for="item in menuItems" :key="item.path" :to="item.path"
          class="flex items-center px-4 py-3 text-gray-600 rounded-lg hover:bg-gray-100 hover:text-primary transition-colors"
          active-class="bg-primary/10 text-primary font-semibold">
          <span class="mr-3 text-xl" v-html="item.icon"></span>
          <span>{{ item.name }}</span>
        </router-link>
      </nav>
      <div class="p-4 border-t border-gray-200">
        <button @click="handleLogout" class="flex items-center w-full px-4 py-3 text-gray-600 rounded-lg hover:bg-red-50 hover:text-red-600 transition-colors">
          <span class="mr-3 text-xl">🚪</span>
          <span>Logout</span>
        </button>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="flex-1 flex flex-col overflow-hidden">
      <header class="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-8">
        <h2 class="text-lg font-semibold text-gray-800">{{ currentRouteName }}</h2>
        <div class="flex items-center space-x-4">
          <button class="p-2 rounded-full hover:bg-gray-100">
            <svg class="w-6 h-6 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"></path></svg>
          </button>
          <div class="flex items-center space-x-2">
            <span class="text-sm font-medium text-gray-700">{{ username }}</span>
            <div class="w-8 h-8 rounded-full bg-primary text-white flex items-center justify-center font-bold">
              {{ userInitials }}
            </div>
          </div>
        </div>
      </header>

      <div class="flex-1 overflow-y-auto p-8">
        <slot />
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import authService from '../services/auth'
import { useToast } from '../composables/useToast'

const toast = useToast()
const route = useRoute()
const router = useRouter()
const currentRouteName = computed(() => route.name)

const currentUser = authService.getCurrentUser()
const username = computed(() => currentUser?.username || 'User')
const userInitials = computed(() => username.value.substring(0, 2).toUpperCase())

const handleLogout = () => {
  authService.logout()
  toast.info('You have been logged out.')
  router.push('/login')
}

const menuItems = [
  { name: 'Overview', path: '/', icon: '📊' },
  { name: 'Campaigns', path: '/campaigns', icon: '🚀' },
  { name: 'Loyalty', path: '/loyalty', icon: '🎁' },
  { name: 'Routes', path: '/routes', icon: '🗺️' },
  { name: 'Assets', path: '/assets', icon: '📦' },
  { name: 'Customers', path: '/customers', icon: '👥' },
  { name: 'Analytics', path: '/analytics', icon: '📈' },
  { name: 'Notifications', path: '/notifications', icon: '🔔' },
  { name: 'Reviews', path: '/reviews', icon: '⭐' },
  { name: 'Settings', path: '/settings', icon: '⚙️' },
]
</script>
