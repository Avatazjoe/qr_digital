from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid

class Business(models.Model):
    PLAN_CHOICES = [('Basic', 'Basic'), ('Pro', 'Pro'), ('Enterprise', 'Enterprise')]
    name = models.CharField(max_length=255)
    address = models.TextField(blank=True, default='')          # FIXED: allow blank
    website = models.URLField(blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    # Brand Identity
    logo = models.ImageField(upload_to='business_logos/', null=True, blank=True)
    primary_color = models.CharField(max_length=7, default='#3b82f6')

    plan = models.CharField(max_length=50, choices=PLAN_CHOICES, default='Pro')
    api_key = models.UUIDField(default=uuid.uuid4, unique=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_businesses')
    auto_ask_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Businesses"
        ordering = ['-created_at']


class TeamMember(models.Model):
    ROLE_CHOICES = [('Owner', 'Owner'), ('Editor', 'Editor'), ('Viewer', 'Viewer')]
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='team_members')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='business_memberships')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Viewer')

    class Meta:
        unique_together = ('business', 'user')
        ordering = ['role', 'user__username']

    def __str__(self):
        return f"{self.user.email} ({self.role})"


class Campaign(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('draft', 'Draft'), ('ended', 'Ended')]
    TYPE_CHOICES = [('geolocated', 'Geolocated'), ('event', 'Event'), ('route', 'Route')]

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='campaigns')
    name = models.CharField(max_length=255)
    description = models.TextField()
    campaign_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft')

    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    radius_meters = models.IntegerField(default=50)
    location_name = models.CharField(max_length=255, blank=True)

    target_claims = models.IntegerField(default=100)
    current_claims = models.IntegerField(default=0)
    reward_value = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']


class LoyaltyProgram(models.Model):
    TYPE_CHOICES = [
        ('stamps', 'Stamps'), ('coupons', 'Coupons'), ('cashback', 'Cashback'),
        ('membership', 'Membership'), ('multipass', 'Multipass')
    ]
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='loyalty_programs')
    name = models.CharField(max_length=255)
    program_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    target_stamps = models.IntegerField(default=5)
    reward_description = models.CharField(max_length=255)
    cashback_percentage = models.FloatField(default=0.0)
    membership_tier = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']


class Route(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('draft', 'Draft')]
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='routes')
    name = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft')
    area = models.CharField(max_length=255)
    checkpoints = models.JSONField(default=list)
    reward_description = models.CharField(max_length=255)
    reward_xp = models.IntegerField(default=0)
    completions = models.IntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Asset(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='assets')
    name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)
    file = models.FileField(upload_to='business_assets/', null=True, blank=True)
    file_size_mb = models.FloatField(default=0.0)
    icon = models.CharField(max_length=10, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-name']


class BusinessCustomer(models.Model):
    SEGMENT_CHOICES = [('new', 'New'), ('silver', 'Silver'), ('gold', 'Gold')]
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='customers')
    user_id = models.CharField(max_length=50)   # stores str(request.user.id)
    visits = models.IntegerField(default=0)
    points = models.IntegerField(default=0)
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    last_seen = models.DateTimeField(auto_now=True)
    segment = models.CharField(max_length=50, choices=SEGMENT_CHOICES, default='new')

    class Meta:
        unique_together = ('business', 'user_id')
        ordering = ['-last_seen']

    def __str__(self):
        return f"{self.user_id} ({self.business.name})"


class StampCard(models.Model):
    customer = models.ForeignKey(BusinessCustomer, on_delete=models.CASCADE, related_name='stamp_cards')
    program = models.ForeignKey(LoyaltyProgram, on_delete=models.CASCADE)
    stamps_collected = models.IntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_updated']


class RouteProgress(models.Model):
    customer = models.ForeignKey(BusinessCustomer, on_delete=models.CASCADE, related_name='route_progress')
    route = models.ForeignKey(Route, on_delete=models.CASCADE)
    completed_checkpoints = models.JSONField(default=list)
    is_completed = models.BooleanField(default=False)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_updated']


class Redemption(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='redemptions')
    customer = models.ForeignKey(BusinessCustomer, on_delete=models.CASCADE, related_name='redemptions')
    campaign = models.ForeignKey(Campaign, on_delete=models.SET_NULL, null=True, blank=True)
    loyalty_program = models.ForeignKey(LoyaltyProgram, on_delete=models.SET_NULL, null=True, blank=True)
    reward_name = models.CharField(max_length=255)
    reward_value = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-timestamp']


class Interaction(models.Model):
    TYPE_CHOICES = [('scan', 'Scan'), ('impression', 'Impression'), ('click', 'Click')]
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='interactions')
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, null=True, blank=True)
    interaction_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-timestamp']


class Notification(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    body = models.TextField()
    target_segment = models.CharField(max_length=50)
    sent_at = models.DateTimeField(default=timezone.now)
    delivery_rate = models.FloatField(default=0.0)

    class Meta:
        ordering = ['-sent_at']


class Review(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='reviews')
    customer_name = models.CharField(max_length=255, default='Anonymous')
    rating = models.IntegerField(default=5)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    is_responded = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']