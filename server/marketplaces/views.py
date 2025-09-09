from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from PIL import Image
import numpy as np
import io
import os
from .models import Product, ProductImage, Order, OrderItem, ImageRecognitionResult, Location, Conversation, Message, WishlistItem
from .serializers import (
    ProductSerializer,
    ProductImageSerializer,
    OrderSerializer,
    OrderItemSerializer,
    ImageRecognitionResultSerializer,
    LocationSerializer,
    ConversationListSerializer,
    ConversationDetailSerializer,
    ConversationCreateSerializer,
    MessageSerializer,
    MessageCreateSerializer,
    WishlistItemSerializer,
)

class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]
    parser_classes = (MultiPartParser, FormParser)
    
    def list(self, request, *args, **kwargs):
        qs = Product.objects.all()
        category = request.GET.get('category')
        search = request.GET.get('search')
        ordering = request.GET.get('ordering')
        status_param = request.GET.get('status')
        if category:
            qs = qs.filter(category__icontains=category)
        if search:
            qs = qs.filter(name__icontains=search)
        if status_param in ['available', 'sold']:
            qs = qs.filter(status=status_param)
        if ordering in ['-created_at', 'created_at', '-price', 'price']:
            qs = qs.order_by(ordering)
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    # Custom action for creating products at a custom route
    @action(detail=False, methods=['post'], url_path='create-product', permission_classes=[IsAuthenticated])
    def create_product(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save(seller=request.user)
        # Handle multiple image uploads
        images = request.FILES.getlist('images')
        if images:
            for image in images:
                ProductImage.objects.create(product=product, image=image)
        # Return the updated product data with images
        updated_serializer = self.get_serializer(product)
        return Response(updated_serializer.data, status=status.HTTP_201_CREATED)


    @action(detail=False, methods=['get'], url_path='sold-by-me', permission_classes=[IsAuthenticated])
    def sold_by_me(self, request):
        products = Product.objects.filter(seller=request.user)
        serializer = ProductSerializer(products, many=True)

        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)
    
    def create(self, request, *args, **kwargs):
        if not request.user or not request.user.is_authenticated:
            return Response({'detail': 'Authentication credentials were not provided.'}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save(seller=request.user)
        images = request.FILES.getlist('images')
        if images:
            for image in images:
                ProductImage.objects.create(product=product, image=image)
        updated_serializer = self.get_serializer(product)
        return Response(updated_serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if not request.user.is_authenticated or instance.seller_id != request.user.id:
            return Response({'detail': 'You do not have permission to edit this product.'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def mark_sold(self, request, pk=None):
        product = self.get_object()
        if product.seller_id != request.user.id:
            return Response({'detail': 'You do not have permission to update this product.'}, status=status.HTTP_403_FORBIDDEN)
        product.status = 'sold'
        product.save(update_fields=['status', 'updated_at'])
        return Response(self.get_serializer(product).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def mark_available(self, request, pk=None):
        product = self.get_object()
        if product.seller_id != request.user.id:
            return Response({'detail': 'You do not have permission to update this product.'}, status=status.HTTP_403_FORBIDDEN)
        product.status = 'available'
        product.save(update_fields=['status', 'updated_at'])
        return Response(self.get_serializer(product).data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if not request.user.is_authenticated or instance.seller_id != request.user.id:
            return Response({'detail': 'You do not have permission to delete this product.'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)


    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class ProductImageViewSet(ModelViewSet):
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        serializer.save()

class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer



class OrderItemViewSet(ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer

class ImageRecognitionResultViewSet(ModelViewSet):
    queryset = ImageRecognitionResult.objects.all()
    serializer_class = ImageRecognitionResultSerializer

class LocationViewSet(ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer

# Messaging viewsets
class ConversationViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(participants=self.request.user).prefetch_related('participants').order_by('-updated_at')

    def get_serializer_class(self):
        if self.action in ['list']:
            return ConversationListSerializer
        if self.action in ['retrieve', 'messages']:
            return ConversationDetailSerializer
        if self.action in ['create', 'start']:
            return ConversationCreateSerializer
        return ConversationListSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        convo = serializer.save()
        data = ConversationDetailSerializer(convo, context={'request': request}).data
        return Response(data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def start(self, request):
        """Start or return an existing conversation by product_id or other_user_id"""
        product_id = request.data.get('product_id')
        other_user_id = request.data.get('other_user_id')
        payload = {}
        if product_id and not other_user_id:
            product = get_object_or_404(Product, pk=product_id)
            payload = {'other_user_id': str(product.seller_id), 'product_id': str(product.id)}
        else:
            payload = {'other_user_id': other_user_id, 'product_id': product_id}
        serializer = ConversationCreateSerializer(data=payload, context={'request': request})
        serializer.is_valid(raise_exception=True)
        convo = serializer.save()
        data = ConversationDetailSerializer(convo, context={'request': request}).data
        return Response(data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        convo = get_object_or_404(self.get_queryset(), pk=pk)
        data = ConversationDetailSerializer(convo, context={'request': request}).data
        return Response(data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        qs = self.get_queryset()
        count = Message.objects.filter(conversation__in=qs).exclude(sender=request.user).exclude(read_by=request.user).count()
        return Response({'unread': count})

class MessageViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    http_method_names = ['post']
    queryset = Message.objects.all()

    def get_serializer_class(self):
        return MessageCreateSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        message = serializer.save()
        data = MessageSerializer(message, context={'request': request}).data
        return Response(data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def read(self, request, pk=None):
        message = get_object_or_404(Message, pk=pk)
        if not message.conversation.participants.filter(pk=request.user.pk).exists():
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        message.read_by.add(request.user)
        return Response({'status': 'ok'})


class WishlistViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = WishlistItemSerializer

    def get_queryset(self):
        return WishlistItem.objects.filter(user=self.request.user).select_related('product')

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def sold_by_me(request):
    products = Product.objects.filter(seller=request.user)
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


def _image_histogram_vector(file_obj) -> np.ndarray:
    try:
        img = Image.open(file_obj).convert('RGB').resize((128, 128))
        # 8 bins per channel => 512-dim histogram
        arr = np.asarray(img)
        hist_r, _ = np.histogram(arr[:, :, 0], bins=8, range=(0, 256))
        hist_g, _ = np.histogram(arr[:, :, 1], bins=8, range=(0, 256))
        hist_b, _ = np.histogram(arr[:, :, 2], bins=8, range=(0, 256))
        vec = np.concatenate([hist_r, hist_g, hist_b]).astype(np.float32)
        vec /= (np.linalg.norm(vec) + 1e-8)
        return vec
    except Exception:
        return None


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8)
    return float(np.dot(a, b) / denom)


@api_view(['POST'])
@permission_classes([AllowAny])
def image_search(request):
    """POST image file in form-data 'image'; returns similar products by naive visual features.
    If 'fashion_model.h5' exists in project root, we can extend later to use it.
    """
    file = request.FILES.get('image')
    if not file:
        return Response({'detail': 'No image provided.'}, status=status.HTTP_400_BAD_REQUEST)

    query_vec = _image_histogram_vector(file)
    if query_vec is None:
        return Response({'detail': 'Unsupported image.'}, status=status.HTTP_400_BAD_REQUEST)

    # Compute similarity against primary images of products
    candidates = []
    products = Product.objects.all().prefetch_related('images')[:500]
    for p in products:
        img_rel = p.images.first()
        if not img_rel or not img_rel.image:
            continue
        try:
            with img_rel.image.open('rb') as f:
                vec = _image_histogram_vector(f)
                if vec is None:
                    continue
                sim = _cosine_similarity(query_vec, vec)
                candidates.append((sim, p))
        except Exception:
            continue

    # Top 20 by similarity
    candidates.sort(key=lambda x: x[0], reverse=True)
    top = [p for _, p in candidates[:20]]
    data = ProductSerializer(top, many=True, context={'request': request}).data
    return Response({'results': data})


@api_view(['GET'])
@permission_classes([AllowAny])
def similar_products(request, product_id):
    """Return visually similar products given a product id."""
    product = get_object_or_404(Product.objects.prefetch_related('images'), pk=product_id)
    img_rel = product.images.first()
    if not img_rel or not img_rel.image:
        return Response({'results': []})

    with img_rel.image.open('rb') as f:
        ref_vec = _image_histogram_vector(f)
    if ref_vec is None:
        return Response({'results': []})

    candidates = []
    products = Product.objects.exclude(pk=product_id).prefetch_related('images')[:500]
    for p in products:
        img_r = p.images.first()
        if not img_r or not img_r.image:
            continue
        try:
            with img_r.image.open('rb') as f2:
                vec = _image_histogram_vector(f2)
                if vec is None:
                    continue
                sim = _cosine_similarity(ref_vec, vec)
                candidates.append((sim, p))
        except Exception:
            continue

    candidates.sort(key=lambda x: x[0], reverse=True)
    top = [p for _, p in candidates[:12]]
    data = ProductSerializer(top, many=True, context={'request': request}).data
    return Response({'results': data})
