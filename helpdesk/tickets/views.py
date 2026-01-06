from rest_framework import generics, status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
from .models import Ticket, Comment
from .serializers import (
    TicketSerializer, TicketCreateSerializer, TicketUpdateSerializer,
    TicketListSerializer, CommentSerializer
)
from .permissions import IsTicketCreatorOrAgent, CanAssignTicket, CanUpdateTicketStatus
from .filters import TicketFilter
from accounts.permissions import IsAdminRole, IsAgentRole

class TicketListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    filterset_class = TicketFilter
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'updated_at', 'priority']
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_admin_role():
            return Ticket.objects.all()
        elif user.is_agent_role():
            return Ticket.objects.filter(assigned_to=user)
        else:
            return Ticket.objects.filter(creator=user)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TicketCreateSerializer
        return TicketListSerializer
    
    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

class TicketDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Ticket.objects.all()
    permission_classes = [IsAuthenticated, IsTicketCreatorOrAgent]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return TicketUpdateSerializer
        return TicketSerializer
    
    def perform_update(self, serializer):
        # Only agents and admins can update status
        if 'status' in serializer.validated_data:
            if not (self.request.user.is_agent_role() or self.request.user.is_admin_role()):
                serializer.validated_data.pop('status')
        
        # Only admins can assign tickets
        if 'assigned_to_id' in serializer.validated_data:
            if not self.request.user.is_admin_role():
                serializer.validated_data.pop('assigned_to_id')
        
        serializer.save()

class AssignTicketView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]
    
    def post(self, request, pk):
        try:
            ticket = Ticket.objects.get(pk=pk)
            agent_id = request.data.get('agent_id')
            
            if agent_id:
                from django.contrib.auth import get_user_model
                User = get_user_model()
                agent = User.objects.get(pk=agent_id, role__in=['agent', 'admin'])
                ticket.assigned_to = agent
                ticket.save()
                return Response({'message': 'Ticket assigned successfully'}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Agent ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        except Ticket.DoesNotExist:
            return Response({'error': 'Ticket not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        ticket_id = self.kwargs.get('ticket_id')
        return Comment.objects.filter(ticket_id=ticket_id)
    
    def perform_create(self, serializer):
        ticket_id = self.kwargs.get('ticket_id')
        ticket = Ticket.objects.get(pk=ticket_id)
        
        # Check if user has access to this ticket
        user = self.request.user
        if not (user.is_admin_role() or ticket.creator == user or ticket.assigned_to == user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to comment on this ticket")
        
        serializer.save(user=self.request.user, ticket=ticket)

class TicketReportView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        days = int(request.query_params.get('days', 7))
        start_date = timezone.now() - timedelta(days=days)
        
        queryset = Ticket.objects.filter(created_at__gte=start_date)
        
        # Filter by user role
        if not request.user.is_admin_role():
            if request.user.is_agent_role():
                queryset = queryset.filter(assigned_to=request.user)
            else:
                queryset = queryset.filter(creator=request.user)
        
        report = {
            'period_days': days,
            'total_tickets': queryset.count(),
            'opened': queryset.filter(status='open').count(),
            'in_progress': queryset.filter(status='in_progress').count(),
            'resolved': queryset.filter(status='resolved').count(),
            'closed': queryset.filter(status='closed').count(),
            'escalated': queryset.filter(status='escalated').count(),
            'by_priority': {
                'high': queryset.filter(priority='high').count(),
                'medium': queryset.filter(priority='medium').count(),
                'low': queryset.filter(priority='low').count(),
            }
        }
        
        return Response(report)