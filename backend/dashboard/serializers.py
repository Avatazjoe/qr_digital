from rest_framework import serializers
from .models import (
    Business, TeamMember, Campaign, LoyaltyProgram, Route, Asset,
    BusinessCustomer, StampCard, Redemption, Interaction, Notification, Review
)

class BusinessSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = '__all__'
        read_only_fields = ['owner', 'api_key']


class TeamMemberSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    # FIXED: make 'user' read-only to prevent assignment of arbitrary user IDs
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = TeamMember
        fields = ('id', 'business', 'user', 'user_email', 'username', 'role')
        read_only_fields = ['business']


class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = '__all__'
        read_only_fields = ['business']


class LoyaltyProgramSerializer(serializers.ModelSerializer):
    enrolled_users = serializers.SerializerMethodField()
    completion_rate = serializers.SerializerMethodField()

    class Meta:
        model = LoyaltyProgram
        fields = '__all__'
        read_only_fields = ['business']

    def get_enrolled_users(self, obj):
        return StampCard.objects.filter(program=obj).count()

    def get_completion_rate(self, obj):
        total = StampCard.objects.filter(program=obj).count()
        if total == 0:
            return 0
        completed = StampCard.objects.filter(program=obj, stamps_collected__gte=obj.target_stamps).count()
        return round((completed / total) * 100, 1)


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = '__all__'
        read_only_fields = ['business']


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = '__all__'
        read_only_fields = ['business', 'file_size_mb']

    def validate_file(self, value):
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("File size cannot exceed 5MB.")
        ext = value.name.split('.')[-1].lower()
        if ext not in ['glb', 'gltf', 'png', 'jpg', 'jpeg', 'svg']:
            raise serializers.ValidationError("Unsupported file extension.")
        return value


class BusinessCustomerSerializer(serializers.ModelSerializer):
    # FIXED: return list of all stamp cards (multiple programs)
    stamps = serializers.SerializerMethodField()

    class Meta:
        model = BusinessCustomer
        fields = '__all__'
        read_only_fields = ['business']

    def get_stamps(self, obj):
        cards = StampCard.objects.filter(customer=obj)
        return [
            {
                "program": card.program.name,
                "stamps": f"{card.stamps_collected}/{card.program.target_stamps}"
            }
            for card in cards
        ]


class StampCardSerializer(serializers.ModelSerializer):
    customer_user_id = serializers.CharField(source='customer.user_id', read_only=True)
    program_name = serializers.CharField(source='program.name', read_only=True)

    class Meta:
        model = StampCard
        fields = '__all__'


class RedemptionSerializer(serializers.ModelSerializer):
    customer_user_id = serializers.CharField(source='customer.user_id', read_only=True)
    campaign_name = serializers.CharField(source='campaign.name', default='General', read_only=True)

    class Meta:
        model = Redemption
        fields = '__all__'
        read_only_fields = ['business']


class InteractionSerializer(serializers.ModelSerializer):
    campaign_name = serializers.CharField(source='campaign.name', default='Scan', read_only=True)

    class Meta:
        model = Interaction
        fields = '__all__'
        read_only_fields = ['business']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
        read_only_fields = ['business']


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ['business']