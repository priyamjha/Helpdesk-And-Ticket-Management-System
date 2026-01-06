import django_filters
from .models import Ticket

class TicketFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(lookup_expr='icontains')
    status = django_filters.ChoiceFilter(choices=Ticket.STATUS_CHOICES)
    priority = django_filters.ChoiceFilter(choices=Ticket.PRIORITY_CHOICES)
    assigned_to = django_filters.NumberFilter(field_name='assigned_to__id')
    creator = django_filters.NumberFilter(field_name='creator__id')
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    
    class Meta:
        model = Ticket
        fields = ['title', 'status', 'priority', 'assigned_to', 'creator']