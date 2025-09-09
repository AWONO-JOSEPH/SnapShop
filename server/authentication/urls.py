# urls.py

from django.urls import path  # type: ignore
from rest_framework_simplejwt.views import TokenRefreshView  # type: ignore
from .views import *
from rest_framework.authtoken.views import ObtainAuthToken  # type: ignore

urlpatterns = [
    path('login/', login_view),
    path('register/', register),
    path('refresh/', TokenRefreshView.as_view()),
    path('api-token-auth/', ObtainAuthToken.as_view()),
    path('users_list/', users_list),
    path('get_user_profile/<str:username>/', get_user_profile),
    path('get_own_profile/', get_own_profile),
    path('update_profile/', update_profile),
    path('upload/profile-picture/', upload_profile_picture),
    path('reset_password_get_token/', reset_password_get_token),
    path('reset_password_confirm/<str:uidb64>/<str:token>/', reset_password_confirm),
]
