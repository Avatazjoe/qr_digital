import axios from 'axios'
import authService from './auth'

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  }
})

api.interceptors.request.use(
  (config) => {
    const token = authService.getAccessToken()
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      authService.logout()
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default {
  // Stats & Analytics
  getStats() {
    return api.get('/stats/')
  },
  getAnalytics() {
    return api.get('/analytics/')
  },
  getHeatmapData() {
    return api.get('/heatmap/')
  },

  // Business & Team
  getBusinessProfile() {
    return api.get('/business/')
  },
  updateBusinessProfile(id, data) {
    if (data instanceof FormData) {
      return api.patch(`/business/${id}/`, data, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
    }
    return api.patch(`/business/${id}/`, data)
  },
  regenerateApiKey(id) {
    return api.post(`/business/${id}/regenerate_api_key/`)
  },
  getTeamMembers() {
    return api.get('/team/')
  },
  inviteTeamMember(data) {
    return api.post('/team/', data)
  },
  deleteTeamMember(id) {
    return api.delete(`/team/${id}/`)
  },

  // Campaigns
  getCampaigns() {
    return api.get('/campaigns/')
  },
  createCampaign(data) {
    return api.post('/campaigns/', data)
  },
  updateCampaign(id, data) {
    return api.patch(`/campaigns/${id}/`, data)
  },
  deleteCampaign(id) {
    return api.delete(`/campaigns/${id}/`)
  },

  // Loyalty
  getLoyaltyPrograms() {
    return api.get('/loyalty/')
  },
  createLoyaltyProgram(data) {
    return api.post('/loyalty/', data)
  },
  updateLoyaltyProgram(id, data) {
    return api.patch(`/loyalty/${id}/`, data)
  },
  deleteLoyaltyProgram(id) {
    return api.delete(`/loyalty/${id}/`)
  },

  // Routes
  getRoutes() {
    return api.get('/routes/')
  },
  createRoute(data) {
    return api.post('/routes/', data)
  },
  updateRoute(id, data) {
    return api.patch(`/routes/${id}/`, data)
  },
  deleteRoute(id) {
    return api.delete(`/routes/${id}/`)
  },

  // Assets
  getAssets() {
    return api.get('/assets/')
  },
  uploadAsset(formData) {
    return api.post('/assets/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  deleteAsset(id) {
    return api.delete(`/assets/${id}/`)
  },

  // Customers & Redemptions
  getCustomers() {
    return api.get('/customers/')
  },
  getRedemptions() {
    return api.get('/redemptions/')
  },
  getInteractions() {
    return api.get('/interactions/')
  },

  // Notifications
  getNotifications() {
    return api.get('/notifications/')
  },
  sendPush(data) {
    return api.post('/notifications/', data)
  },

  // Reviews
  getReviews() {
    return api.get('/reviews/')
  },
  markReviewResponded(id) {
    return api.post(`/reviews/${id}/mark_responded/`)
  },
  updateReview(id, data) {
    return api.patch(`/reviews/${id}/`, data)
  }
}
