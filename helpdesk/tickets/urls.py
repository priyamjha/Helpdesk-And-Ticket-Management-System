from django.urls import path
from .views import (
    TicketListCreateView, TicketDetailView, AssignTicketView,
    CommentListCreateView, TicketReportView
)

urlpatterns = [
    # Ticket Management
    path('', TicketListCreateView.as_view(), name='ticket-list-create'),
    path('<int:pk>/', TicketDetailView.as_view(), name='ticket-detail'),
    path('<int:pk>/assign/', AssignTicketView.as_view(), name='ticket-assign'),
    
    # Comments
    path('<int:ticket_id>/comments/', CommentListCreateView.as_view(), name='ticket-comments'),
    
    # Reports
    path('reports/', TicketReportView.as_view(), name='ticket-reports'),
]