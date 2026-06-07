import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import CampaignsView from '../views/CampaignsView.vue'
import LoyaltyView from '../views/LoyaltyView.vue'
import RoutesView from '../views/RoutesView.vue'
import AssetsView from '../views/AssetsView.vue'
import CustomersView from '../views/CustomersView.vue'
import AnalyticsView from '../views/AnalyticsView.vue'
import NotificationsView from '../views/NotificationsView.vue'
import ReviewsView from '../views/ReviewsView.vue'
import SettingsView from '../views/SettingsView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import authService from '../services/auth'

const routes = [
  { path: '/login', name: 'Login', component: LoginView, meta: { public: true } },
  { path: '/register', name: 'Register', component: RegisterView, meta: { public: true } },
  { path: '/', name: 'Overview', component: DashboardView },
  { path: '/campaigns', name: 'Campaigns', component: CampaignsView },
  { path: '/loyalty', name: 'Loyalty', component: LoyaltyView },
  { path: '/routes', name: 'Routes', component: RoutesView },
  { path: '/assets', name: 'Assets', component: AssetsView },
  { path: '/customers', name: 'Customers', component: CustomersView },
  { path: '/analytics', name: 'Analytics', component: AnalyticsView },
  { path: '/notifications', name: 'Notifications', component: NotificationsView },
  { path: '/reviews', name: 'Reviews', component: ReviewsView },
  { path: '/settings', name: 'Settings', component: SettingsView },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const loggedIn = !!authService.getAccessToken()

  if (!to.meta.public && !loggedIn) {
    return next('/login')
  }

  if (to.meta.public && loggedIn) {
    return next('/')
  }

  next()
})

export default router
