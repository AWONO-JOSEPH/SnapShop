from rest_framework import serializers  # type: ignore
from django.contrib.auth import get_user_model  # type: ignore
from .models import *

User = get_user_model()

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['image']

class ProductSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()
    seller = serializers.SerializerMethodField()

    def get_images(self, obj):
        request = self.context.get('request')
        images = []
        for img in obj.images.all():
            if img.image:
                if request:
                    images.append(request.build_absolute_uri(img.image.url))
                else:
                    images.append(img.image.url)
        return images

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'category', 'status', 'created_at', 'updated_at', 'images', 'seller']
        read_only_fields = ['images', 'seller']

    def get_seller(self, obj):
        if not obj.seller_id:
            return None
        return {
            'id': str(obj.seller_id),
            'username': obj.seller.username,
            'town': getattr(obj.seller, 'Town', None),
        }

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = '__all__'

class ImageRecognitionResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImageRecognitionResult
        fields = '__all__'

class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = '__all__'

# Messaging serializers
class ParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']

class MessageSerializer(serializers.ModelSerializer):
    sender = ParticipantSerializer(read_only=True)
    read = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ['id', 'sender', 'content', 'created_at', 'read']
        read_only_fields = ['id', 'sender', 'created_at', 'read']

    def get_read(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.read_by.filter(pk=request.user.pk).exists()
        return False

class ConversationBaseSerializer(serializers.ModelSerializer):
    participants = ParticipantSerializer(many=True, read_only=True)
    product = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'participants', 'product', 'created_at', 'updated_at']
        read_only_fields = ['id', 'participants', 'created_at', 'updated_at']

    def get_product(self, obj):
        if not obj.product:
            return None
        return {
            'id': str(obj.product.id),
            'name': obj.product.name,
            'price': str(obj.product.price),
        }

class ConversationListSerializer(ConversationBaseSerializer):
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta(ConversationBaseSerializer.Meta):
        fields = ConversationBaseSerializer.Meta.fields + ['last_message', 'unread_count']

    def get_last_message(self, obj):
        last_msg = obj.messages.order_by('-created_at').first()
        if not last_msg:
            return None
        return MessageSerializer(last_msg, context=self.context).data

    def get_unread_count(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return 0
        # messages not sent by current user and not marked read by current user
        return obj.messages.exclude(sender=request.user).exclude(read_by=request.user).count()

class ConversationDetailSerializer(ConversationBaseSerializer):
    messages = serializers.SerializerMethodField()

    class Meta(ConversationBaseSerializer.Meta):
        fields = ConversationBaseSerializer.Meta.fields + ['messages']

    def get_messages(self, obj):
        qs = obj.messages.select_related('sender').order_by('created_at')
        return MessageSerializer(qs, many=True, context=self.context).data

class ConversationCreateSerializer(serializers.ModelSerializer):
    # Create a conversation optionally tied to a product; participants will include request.user and other_user
    other_user_id = serializers.UUIDField(write_only=True)
    product_id = serializers.UUIDField(required=False, allow_null=True, write_only=True)

    class Meta:
        model = Conversation
        fields = ['id', 'other_user_id', 'product_id']
        read_only_fields = ['id']

    def validate(self, attrs):
        request = self.context['request']
        other_user_id = attrs.get('other_user_id')
        if str(request.user.id) == str(other_user_id):
            raise serializers.ValidationError('Cannot start a conversation with yourself.')
        return attrs

    def create(self, validated_data):
        request = self.context['request']
        other_user_id = validated_data.pop('other_user_id')
        product_id = validated_data.pop('product_id', None)
        other_user = User.objects.get(pk=other_user_id)
        product = None
        if product_id:
            product = Product.objects.filter(pk=product_id).first()
        # Try to find existing conversation with same participants and product
        convo = (
            Conversation.objects
            .filter(product=product, participants__in=[request.user])
            .filter(participants__in=[other_user])
            .distinct()
            .first()
        )
        if convo:
            return convo
        convo = Conversation.objects.create(product=product)
        convo.participants.add(request.user, other_user)
        return convo

class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'conversation', 'content']
        read_only_fields = ['id']

    def create(self, validated_data):
        request = self.context['request']
        message = Message.objects.create(
            sender=request.user,
            **validated_data
        )
        # touch conversation updated_at
        Conversation.objects.filter(pk=message.conversation_id).update(updated_at=message.created_at)
        return message


class WishlistItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = WishlistItem
        fields = ['id', 'product', 'product_id', 'created_at']
        read_only_fields = ['id', 'product', 'created_at']

    def create(self, validated_data):
        request = self.context['request']
        product_id = validated_data.pop('product_id')
        product = Product.objects.get(pk=product_id)
        obj, _ = WishlistItem.objects.get_or_create(user=request.user, product=product)
        return obj
