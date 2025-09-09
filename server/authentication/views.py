from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import api_view, permission_classes
from django.contrib.auth import authenticate, get_user_model
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import *
from .serialisers import (
    UserLoginSerializer,
    UserPublicSerializer,
    UserUpdateSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
)
from django.core.files.storage import default_storage

from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.html import strip_tags
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.conf import settings
from django.utils.encoding import force_bytes

import base64

User = get_user_model()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    serializer = UserPublicSerializer(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
        'user': serializer.data
    }

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    if request.method == 'POST':
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token = get_tokens_for_user(user)
            return Response({'token': token, 'msg': 'Registration Successful'}, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=400)

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    if request.method == 'POST':
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data.get('username')
        email = serializer.validated_data.get('email')
        password = serializer.validated_data.get('password')
        if email and not username:
            # If logging in by email, map to username if USERNAME_FIELD is not email
            from django.contrib.auth import get_user_model
            UserModel = get_user_model()
            try:
                u = UserModel.objects.get(email=email)
                username = u.username
            except UserModel.DoesNotExist:
                username = None
        user = authenticate(username=username, password=password)
        if user is not None:
            token = get_tokens_for_user(user)
            return Response({'token': token, 'msg': 'Login Success'}, status=status.HTTP_200_OK)
        return Response({'errors': {'non_field_errors': ['Username or password is not valid']}}, status=status.HTTP_401_UNAUTHORIZED)

def send_reset_password_get_token(user):
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    reset_password_link = f"{settings.FRONTEND_URL}reset-password-confirm/{uid}/{token}/"
    message = render_to_string('reset_password_email.html', {'reset_password_link': reset_password_link})
    plain_message = strip_tags(message)
    send_mail(
        subject="Reset Password",
        message=plain_message,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user.email],
        html_message=message,
    )
    return {'status': 'email envoyé'}

@api_view(['POST'])
def reset_password_confirm(request, uidb64, token):
    if request.method == 'POST':
        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user is None or not default_token_generator.check_token(user, token):
            return Response({'error': 'Token invalide'}, status=400)

        password = request.data['password']
        confirm_password = request.data['confirm_password']

        if password != confirm_password:
            return Response({'error': 'Les deux mots de passent de correspondent pas'}, status=400)

        user.set_password(password)
        user.save()

        return Response({'status': 'Mot de passe changé avec success'}, status=200)

    return Response({'error': 'Invalid request method.'}, status=400)

@api_view(['POST'])
def reset_password_get_token(request):
    if request.method == 'POST':
        email = request.data['email']
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'error': 'Aucun utilisateur avec cette adrese mail'}, status=400)

        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        reset_password_link = f"{settings.FRONTEND_URL}reset-password-confirm/{uid}/{token}/"
        message = render_to_string('reset_password_email.html', {'reset_password_link': reset_password_link})
        plain_message = strip_tags(message)
        send_mail(
            subject="Reset Password",
            message=plain_message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[email],
            html_message=message,
        )
        return Response({'status': 'email envoyé'}, status=200)

    return Response({'error': 'Methode non valide'}, status=400)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def users_list(request):
    users = User.objects.exclude(pk=request.user.id)
    serializer = UserPublicSerializer(users, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])

def get_user_profile(request, username):
    try:
        user = get_object_or_404(User, username=username)
        user_profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        return Response({'error': 'UserProfile not found'}, status=status.HTTP_404_NOT_FOUND)
    user_data = UserPublicSerializer(user).data
    profile_data = UserProfileSerializer(user_profile, context={'request': request}).data
    combined = {**user_data, **profile_data}
    return Response(combined, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([IsAuthenticated])

def get_own_profile(request):
    user_profile, _ = UserProfile.objects.get_or_create(user=request.user)
    user_data = UserPublicSerializer(request.user).data
    profile_data = UserProfileSerializer(user_profile, context={'request': request}).data
    combined = {**user_data, **profile_data}
    return Response(combined, status=status.HTTP_200_OK)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])

def update_profile(request):
    user = request.user
    data = request.data.copy()
    if 'town' in data and 'Town' not in data:
        data['Town'] = data.pop('town')

    user_serializer = UserUpdateSerializer(user, data=data, partial=True)
    if not user_serializer.is_valid():
        return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    user_serializer.save()

    # Ensure profile exists; profile fields are minimal for now
    UserProfile.objects.get_or_create(user=user)

    token = get_tokens_for_user(user)
    return Response(token, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([IsAuthenticated])

def upload_profile_picture(request):
    if 'profile_picture' not in request.FILES:
        return Response({"error": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)

    file = request.FILES['profile_picture']
    file_path = default_storage.save(f'profile_pictures/{file.name}', file)
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    user_profile.profile_picture = file_path
    user_profile.save()
    return Response({"message": "Profile picture uploaded successfully!", "file_path": file_path}, status=status.HTTP_201_CREATED)
