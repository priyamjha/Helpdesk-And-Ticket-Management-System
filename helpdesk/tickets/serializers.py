from rest_framework import serializers
from .models import Ticket, Comment
from accounts.serializers import UserSerializer

class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Comment
        fields = ['id', 'ticket', 'user', 'user_id', 'text', 'created_at']
        read_only_fields = ['id', 'created_at', 'user']

class TicketSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    assigned_to_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    comments = CommentSerializer(many=True, read_only=True)
    comments_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Ticket
        fields = [
            'id', 'title', 'description', 'priority', 'status',
            'creator', 'assigned_to', 'assigned_to_id',
            'created_at', 'updated_at', 'escalated_at', 'resolved_at',
            'comments', 'comments_count', 'is_escalated'
        ]
        read_only_fields = ['id', 'creator', 'created_at', 'escalated_at', 'resolved_at']
    
    def get_comments_count(self, obj):
        return obj.comments.count()
    
    def create(self, validated_data):
        validated_data['creator'] = self.context['request'].user
        return super().create(validated_data)

class TicketCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['title', 'description', 'priority']

class TicketUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['title', 'description', 'priority', 'status', 'assigned_to_id']
        extra_kwargs = {
            'title': {'required': False},
            'description': {'required': False},
        }

class TicketListSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Ticket
        fields = [
            'id', 'title', 'priority', 'status',
            'creator', 'assigned_to', 'created_at', 'updated_at', 'comments_count'
        ]
    
    def get_comments_count(self, obj):
        return obj.comments.count()