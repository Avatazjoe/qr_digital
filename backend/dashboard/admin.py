from django.contrib import admin
from .models import Business, TeamMember, Campaign, LoyaltyProgram, Route, Asset, BusinessCustomer, Redemption, Interaction, Notification, Review

@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'plan', 'created_at')
    search_fields = ('name', 'owner__username')

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('business', 'user', 'role')
    list_filter = ('role',)

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('name', 'business', 'campaign_type', 'status', 'current_claims', 'target_claims')
    list_filter = ('status', 'campaign_type')

@admin.register(LoyaltyProgram)
class LoyaltyProgramAdmin(admin.ModelAdmin):
    list_display = ('name', 'business', 'program_type', 'is_active')
    list_filter = ('program_type', 'is_active')

@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'business', 'status', 'area', 'completions')

@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('name', 'business', 'file_type', 'file_size_mb')

@admin.register(BusinessCustomer)
class BusinessCustomerAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'business', 'segment', 'visits', 'points', 'last_seen')
    list_filter = ('segment',)

@admin.register(Redemption)
class RedemptionAdmin(admin.ModelAdmin):
    list_display = ('customer', 'reward_name', 'campaign', 'timestamp')
    list_filter = ('timestamp',)

@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ('business', 'campaign', 'interaction_type', 'timestamp')
    list_filter = ('interaction_type', 'timestamp')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'business', 'target_segment', 'sent_at')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('business', 'customer_name', 'rating', 'created_at')
    list_filter = ('rating',)
