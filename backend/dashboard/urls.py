from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'business', views.BusinessViewSet, basename='business')
router.register(r'team', views.TeamMemberViewSet, basename='team')
router.register(r'campaigns', views.CampaignViewSet, basename='campaign')
router.register(r'loyalty', views.LoyaltyProgramViewSet, basename='loyalty')
router.register(r'routes', views.RouteViewSet, basename='route')
router.register(r'assets', views.AssetViewSet, basename='asset')
router.register(r'customers', views.BusinessCustomerViewSet, basename='customer')
router.register(r'notifications', views.NotificationViewSet, basename='notification')
router.register(r'reviews', views.ReviewViewSet, basename='review')
router.register(r'redemptions', views.RedemptionViewSet, basename='redemption')
router.register(r'interactions', views.InteractionViewSet, basename='interaction')

urlpatterns = [
    path('stats/', views.dashboard_stats, name='dashboard-stats'),
    path('analytics/', views.analytics_data, name='analytics-data'),
    path('ping/', views.ping, name='ping'),

    # Hunt App (Consumer) Endpoints
    path('hunt/nearby/', views.nearby_anchors, name='hunt-nearby'),
    path('hunt/claim/', views.claim_reward, name='hunt-claim'),
    path('hunt/log-interaction/', views.log_interaction, name='hunt-log-interaction'),
    path('hunt/collect-stamp/', views.collect_stamp, name='hunt-collect-stamp'),

    path('', include(router.urls)),
]
