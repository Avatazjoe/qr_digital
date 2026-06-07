from django.db.models import Count, Q, Sum, Avg
from django.utils import timezone
from datetime import timedelta
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes, authentication_classes, action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import (
    Business, TeamMember, Campaign, LoyaltyProgram, Route, Asset,
    BusinessCustomer, Redemption, Interaction, Notification, Review, StampCard, RouteProgress
)
from .serializers import (
    BusinessSerializer, TeamMemberSerializer, CampaignSerializer,
    LoyaltyProgramSerializer, RouteSerializer, AssetSerializer,
    BusinessCustomerSerializer, NotificationSerializer,
    ReviewSerializer, RedemptionSerializer, InteractionSerializer,
    StampCardSerializer
)

class IsBusinessStaff(permissions.BasePermission):
    """
    Permission check to allow access if user is authenticated.
    Object-level checks ensure they own or manage the specific entity.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        user = request.user
        if isinstance(obj, Business):
            return obj.owner == user or obj.team_members.filter(user=user).exists()

        if hasattr(obj, 'business'):
            biz = obj.business
            return biz.owner == user or biz.team_members.filter(user=user).exists()

        return False

class BusinessViewSet(viewsets.ModelViewSet):
    serializer_class = BusinessSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessStaff]

    def get_queryset(self):
        user = self.request.user
        return Business.objects.filter(
            Q(owner=user) | Q(team_members__user=user)
        ).distinct().order_by('-created_at')

    @action(detail=True, methods=['post'])
    def regenerate_api_key(self, request, pk=None):
        business = self.get_object()
        # Only the actual owner or 'Owner' role members should rotate keys
        is_owner = business.owner == request.user or \
                   TeamMember.objects.filter(business=business, user=request.user, role='Owner').exists()

        if not is_owner:
            raise PermissionDenied("Only business owners can regenerate API keys.")

        import uuid
        business.api_key = uuid.uuid4()
        business.save()
        return Response({'api_key': business.api_key})

class TeamMemberViewSet(viewsets.ModelViewSet):
    serializer_class = TeamMemberSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessStaff]

    def get_queryset(self):
        user = self.request.user
        return TeamMember.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('user', 'business').distinct().order_by('role')

    def perform_create(self, serializer):
        # Find a business where the user has Owner privileges
        business = Business.objects.filter(
            Q(owner=self.request.user) | Q(team_members__user=self.request.user, team_members__role='Owner')
        ).first()

        if not business:
            raise PermissionDenied("Account Error: You don't have permission to add members. Please ensure you are an Owner.")

        email = self.request.data.get('email')
        if not email:
            raise ValidationError({"email": "Email is required to invite a team member."})

        from django.contrib.auth.models import User
        user = User.objects.filter(email=email).first()
        if not user:
            username = email.split('@')[0]
            user = User.objects.create_user(username=username, email=email, password='TemporaryPassword123!')

        serializer.save(business=business, user=user)

class BaseBusinessViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsBusinessStaff]

    def get_business(self):
        user = self.request.user
        business = Business.objects.filter(
            Q(owner=user) | Q(team_members__user=user)
        ).first()
        if not business:
            raise PermissionDenied("Profile Error: You must set up a Business account in Settings before creating content.")
        return business

    def perform_create(self, serializer):
        serializer.save(business=self.get_business())

class CampaignViewSet(BaseBusinessViewSet):
    serializer_class = CampaignSerializer
    def get_queryset(self):
        user = self.request.user
        return Campaign.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business').distinct().order_by('-created_at')

class LoyaltyProgramViewSet(BaseBusinessViewSet):
    serializer_class = LoyaltyProgramSerializer
    def get_queryset(self):
        user = self.request.user
        return LoyaltyProgram.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business').distinct().order_by('-created_at')

class RouteViewSet(BaseBusinessViewSet):
    serializer_class = RouteSerializer
    def get_queryset(self):
        user = self.request.user
        return Route.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business').distinct().order_by('name')

class AssetViewSet(BaseBusinessViewSet):
    serializer_class = AssetSerializer
    def get_queryset(self):
        user = self.request.user
        return Asset.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business').distinct().order_by('-name')

    def perform_create(self, serializer):
        file = self.request.FILES.get('file')
        file_size_mb = 0
        if file:
            file_size_mb = round(file.size / (1024 * 1024), 2)
        serializer.save(business=self.get_business(), file_size_mb=file_size_mb)

class BusinessCustomerViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BusinessCustomerSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessStaff]
    def get_queryset(self):
        user = self.request.user
        return BusinessCustomer.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business').distinct().order_by('-last_seen')

class NotificationViewSet(BaseBusinessViewSet):
    serializer_class = NotificationSerializer
    def get_queryset(self):
        user = self.request.user
        return Notification.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business').distinct().order_by('-sent_at')

class ReviewViewSet(BaseBusinessViewSet):
    serializer_class = ReviewSerializer
    def get_queryset(self):
        user = self.request.user
        return Review.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business').distinct().order_by('-created_at')

    @action(detail=True, methods=['post'])
    def mark_responded(self, request, pk=None):
        review = self.get_object()
        review.is_responded = True
        review.save()
        return Response({'status': 'responded'})

class RedemptionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RedemptionSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessStaff]
    def get_queryset(self):
        user = self.request.user
        return Redemption.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business', 'customer', 'campaign').distinct().order_by('-timestamp')

class InteractionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InteractionSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessStaff]
    def get_queryset(self):
        user = self.request.user
        return Interaction.objects.filter(
            Q(business__owner=user) | Q(business__team_members__user=user)
        ).select_related('business', 'campaign').distinct().order_by('-timestamp')

@api_view(['GET'])
@authentication_classes([])
@permission_classes([permissions.AllowAny])
def ping(request):
    return Response({"status": "ok", "message": "API is reachable", "timestamp": timezone.now()})

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    user = request.user
    business = Business.objects.filter(
        Q(owner=user) | Q(team_members__user=user)
    ).first()

    if not business:
        return Response({
            'active_campaigns': 0, 'redemptions_today': 0, 'foot_traffic': 0,
            'redemption_rate': 0, 'revenue_attribution': []
        })

    today = timezone.now().date()

    active_campaigns = Campaign.objects.filter(business=business, status='active').count()
    redemptions_today = Redemption.objects.filter(business=business, timestamp__date=today).count()
    foot_traffic = Interaction.objects.filter(business=business, timestamp__date=today).count()

    scans = Interaction.objects.filter(business=business, timestamp__date=today, interaction_type='scan').count()
    redemptions = redemptions_today
    redemption_rate = (redemptions / scans * 100) if scans > 0 else 0

    attribution_data = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        day_redemptions = Redemption.objects.filter(business=business, timestamp__date=date)

        campaign_count = day_redemptions.exclude(campaign=None).count()
        organic_count = day_redemptions.filter(campaign=None).count()

        attribution_data.append({
            'day': date.strftime('%a'),
            'campaign': campaign_count,
            'organic': organic_count
        })

    return Response({
        'active_campaigns': active_campaigns,
        'redemptions_today': redemptions_today,
        'foot_traffic': foot_traffic,
        'redemption_rate': round(redemption_rate, 1),
        'revenue_attribution': attribution_data
    })

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def analytics_data(request):
    user = request.user
    business = Business.objects.filter(
        Q(owner=user) | Q(team_members__user=user)
    ).first()

    if not business:
        return Response({"error": "Business not found"}, status=404)

    total_interactions = Interaction.objects.filter(business=business).count()
    scans = Interaction.objects.filter(business=business, interaction_type='scan').count()
    redemptions = Redemption.objects.filter(business=business).count()

    funnel = [
        {"label": "Impressions", "value": total_interactions, "percentage": 100},
        {"label": "Scans", "value": scans, "percentage": round((scans/total_interactions*100), 1) if total_interactions > 0 else 0},
        {"label": "Redemptions", "value": redemptions, "percentage": round((redemptions/total_interactions*100), 1) if total_interactions > 0 else 0},
    ]

    total_value_redeemed = Redemption.objects.filter(business=business).aggregate(total=Sum('reward_value'))['total'] or 0
    estimated_cost = total_interactions * 0.05 + 10
    calculated_roi = round(((float(total_value_redeemed) - estimated_cost) / estimated_cost * 100), 1) if estimated_cost > 0 else 0

    return Response({
        "funnel": funnel,
        "roi": max(calculated_roi, 0),
        "roi_change": "+28% vs last month"
    })

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def heatmap_data(request):
    user = request.user
    business = Business.objects.filter(
        Q(owner=user) | Q(team_members__user=user)
    ).first()

    interactions = Interaction.objects.filter(business=business).exclude(latitude=None)
    data = interactions.values('latitude', 'longitude').annotate(weight=Count('id'))
    return Response(list(data))

# --- Hunt App (Mobile) Endpoints ---

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def nearby_anchors(request):
    lat = request.query_params.get('lat')
    lng = request.query_params.get('lng')
    if not lat or not lng:
        return Response({"error": "Location required"}, status=400)

    try:
        radius = 0.02
        campaigns = Campaign.objects.filter(
            status='active',
            latitude__range=(float(lat)-radius, float(lat)+radius),
            longitude__range=(float(lng)-radius, float(lng)+radius)
        ).select_related('business').order_by('-created_at')
        return Response(CampaignSerializer(campaigns, many=True).data)
    except ValueError:
        return Response({"error": "Invalid coordinates"}, status=400)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def log_interaction(request):
    campaign_id = request.data.get('campaign_id')
    interaction_type = request.data.get('type', 'scan')
    lat = request.data.get('lat')
    lng = request.data.get('lng')

    campaign = Campaign.objects.filter(id=campaign_id).first()
    if not campaign:
        return Response({"error": "Campaign not found"}, status=404)

    Interaction.objects.create(
        business=campaign.business,
        campaign=campaign,
        interaction_type=interaction_type,
        latitude=lat,
        longitude=lng
    )
    return Response({"status": "success"})

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def claim_reward(request):
    campaign_id = request.data.get('campaign_id')
    lat = request.data.get('lat')
    lng = request.data.get('lng')

    campaign = Campaign.objects.filter(id=campaign_id, status='active').first()
    if not campaign:
        return Response({"error": "Active campaign not found"}, status=404)

    customer, _ = BusinessCustomer.objects.get_or_create(
        business=campaign.business, user_id=request.user.username
    )

    redemption = Redemption.objects.create(
        business=campaign.business, customer=customer,
        campaign=campaign, reward_name=campaign.name,
        reward_value=campaign.reward_value,
        latitude=lat, longitude=lng
    )

    campaign.current_claims += 1
    campaign.save()

    return Response({"status": "success", "redemption_id": redemption.id})

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def collect_stamp(request):
    program_id = request.data.get('program_id')
    program = LoyaltyProgram.objects.filter(id=program_id, is_active=True).first()
    if not program:
        return Response({"error": "Active loyalty program not found"}, status=404)

    customer, _ = BusinessCustomer.objects.get_or_create(
        business=program.business, user_id=request.user.username
    )

    card, created = StampCard.objects.get_or_create(customer=customer, program=program)
    card.stamps_collected += 1
    card.save()

    return Response({
        "status": "success",
        "stamps": card.stamps_collected,
        "target": program.target_stamps,
        "completed": card.stamps_collected >= program.target_stamps
    })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_route_progress(request):
    route_id = request.data.get('route_id')
    checkpoint_index = request.data.get('checkpoint_index')

    route = Route.objects.filter(id=route_id, status='active').first()
    if not route:
        return Response({"error": "Active route not found"}, status=404)

    customer, _ = BusinessCustomer.objects.get_or_create(
        business=route.business, user_id=request.user.username
    )

    progress, created = RouteProgress.objects.get_or_create(customer=customer, route=route)
    if checkpoint_index not in progress.completed_checkpoints:
        progress.completed_checkpoints.append(checkpoint_index)

        if len(progress.completed_checkpoints) >= len(route.checkpoints):
            progress.is_completed = True
            route.completions += 1
            route.save()

        progress.save()

    return Response({
        "status": "success",
        "completed_count": len(progress.completed_checkpoints),
        "total_checkpoints": len(route.checkpoints),
        "is_completed": progress.is_completed
    })
