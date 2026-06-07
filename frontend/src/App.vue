<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import DashboardLayout from './components/DashboardLayout.vue'
import Toast from './components/Toast.vue'

const route = useRoute()
const isPublic = computed(() => route.meta.public)
</script>

<template>
  <template v-if="isPublic">
    <router-view />
  </template>
  <template v-else>
    <DashboardLayout>
      <router-view />
    </DashboardLayout>
  </template>

  <Toast />
</template>

<style>
@import './style.css';
</style>
