from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'product-images', ProductImageViewSet)
router.register(r'orders', OrderViewSet)
router.register(r'order-items', OrderItemViewSet)
router.register(r'image-recognition-results', ImageRecognitionResultViewSet)
router.register(r'locations', LocationViewSet)
router.register(r'conversations', ConversationViewSet, basename='conversation')
router.register(r'messages', MessageViewSet, basename='message')
router.register(r'wishlist', WishlistViewSet, basename='wishlist')

urlpatterns = [
    path('', include(router.urls)),  # This gives /api/products/
    path('image-search/', image_search, name='image-search'),
    path('products/<uuid:product_id>/similar/', similar_products, name='similar-products'),
]
