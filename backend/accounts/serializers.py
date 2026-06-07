from rest_framework import serializers
from django.contrib.auth.models import User
from dashboard.models import Business, TeamMember

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email')

class RegisterSerializer(serializers.ModelSerializer):
    business_name = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'business_name')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        business_name = validated_data.pop('business_name')
        user = User.objects.create_user(
            validated_data['username'],
            validated_data['email'],
            validated_data['password']
        )
        # Create a business for the new user
        business = Business.objects.create(name=business_name, owner=user)
        # Add the owner to the TeamMember list with Owner role
        TeamMember.objects.create(business=business, user=user, role='Owner')
        return user
