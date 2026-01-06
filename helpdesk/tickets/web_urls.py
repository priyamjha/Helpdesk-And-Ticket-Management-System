from django.urls import path
from .web_views import (
    dashboard_view, ticket_list_view, ticket_create_view,
    ticket_detail_view, ticket_update_view, ticket_delete_view,
    reports_view
)

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('tickets/', ticket_list_view, name='ticket-list-web'),
    path('tickets/create/', ticket_create_view, name='ticket-create-web'),
    path('tickets/<int:pk>/', ticket_detail_view, name='ticket-detail-web'),
    path('tickets/<int:pk>/update/', ticket_update_view, name='ticket-update-web'),
    path('tickets/<int:pk>/delete/', ticket_delete_view, name='ticket-delete-web'),
    path('reports/', reports_view, name='reports'),
]