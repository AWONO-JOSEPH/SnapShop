from rest_framework import serializers
from .models import User, UserProfile


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=False)
    password = serializers.CharField()

    def validate(self, attrs):
        username = attrs.get('username')
        email = attrs.get('email')
        if not username and not email:
            raise serializers.ValidationError({'username': ['This field is required.']})
        return attrs


class UserPublicSerializer(serializers.ModelSerializer):
    # Map 'Town' model field to 'town' in API responses
    town = serializers.CharField(source='Town', required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'town']


class UserUpdateSerializer(serializers.ModelSerializer):
    # Accept 'Town' updates; frontend may send 'town' which will be mapped in the view
    Town = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'Town']


class UserProfileSerializer(serializers.ModelSerializer):
    profile_picture = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = ['profile_picture']

    def get_profile_picture(self, obj):
        if not obj.profile_picture:
            return None
        request = self.context.get('request')
        url = obj.profile_picture.url
        if request is not None:
            return request.build_absolute_uri(url)
        return url


class UserRegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email', 'username', 'last_name', 'password', 'first_name', 'DOB', 'Town']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def validate(self, attrs):
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
