from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
from .models import Ticket, Comment
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def dashboard_view(request):
    user = request.user
    
    if user.is_admin_role():
        tickets = Ticket.objects.all()
    elif user.is_agent_role():
        tickets = Ticket.objects.filter(assigned_to=user)
    else:
        tickets = Ticket.objects.filter(creator=user)
    
    context = {
        'total_tickets': tickets.count(),
        'open_tickets': tickets.filter(status='open').count(),
        'in_progress_tickets': tickets.filter(status='in_progress').count(),
        'resolved_tickets': tickets.filter(status='resolved').count(),
        'escalated_tickets': tickets.filter(status='escalated').count(),
        'recent_tickets': tickets[:5],
    }
    
    return render(request, 'tickets/dashboard.html', context)

@login_required
def ticket_list_view(request):
    user = request.user
    
    if user.is_admin_role():
        tickets = Ticket.objects.all()
    elif user.is_agent_role():
        tickets = Ticket.objects.filter(assigned_to=user)
    else:
        tickets = Ticket.objects.filter(creator=user)
    
    # Filters
    status_filter = request.GET.get('status')
    priority_filter = request.GET.get('priority')
    search = request.GET.get('search')
    
    if status_filter:
        tickets = tickets.filter(status=status_filter)
    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)
    if search:
        tickets = tickets.filter(
            Q(title__icontains=search) | Q(description__icontains=search)
        )
    
    tickets = tickets.order_by('-created_at')
    
    context = {
        'tickets': tickets,
        'status_choices': Ticket.STATUS_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
    }
    
    return render(request, 'tickets/ticket_list.html', context)

@login_required
def ticket_create_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        priority = request.POST.get('priority', 'medium')
        
        ticket = Ticket.objects.create(
            title=title,
            description=description,
            priority=priority,
            creator=request.user
        )
        
        messages.success(request, f'Ticket #{ticket.id} created successfully!')
        return redirect('ticket-detail-web', pk=ticket.id)
    
    context = {
        'priority_choices': Ticket.PRIORITY_CHOICES,
    }
    return render(request, 'tickets/ticket_create.html', context)

@login_required
def ticket_detail_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    user = request.user
    
    # Check permissions
    if not (user.is_admin_role() or ticket.creator == user or ticket.assigned_to == user):
        messages.error(request, "You don't have permission to view this ticket.")
        return redirect('ticket-list-web')
    
    comments = ticket.comments.all()
    
    # Add comment
    if request.method == 'POST' and 'comment_text' in request.POST:
        comment_text = request.POST.get('comment_text')
        Comment.objects.create(
            ticket=ticket,
            user=user,
            text=comment_text
        )
        messages.success(request, 'Comment added successfully!')
        return redirect('ticket-detail-web', pk=pk)
    
    context = {
        'ticket': ticket,
        'comments': comments,
        'can_edit': user.is_admin_role() or user.is_agent_role() or ticket.creator == user,
        'can_assign': user.is_admin_role(),
        'agents': User.objects.filter(Q(role='agent') | Q(role='admin')) if user.is_admin_role() else None,
    }
    
    return render(request, 'tickets/ticket_detail.html', context)

@login_required
def ticket_update_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    user = request.user
    
    # Check permissions
    if not (user.is_admin_role() or user.is_agent_role() or ticket.creator == user):
        messages.error(request, "You don't have permission to update this ticket.")
        return redirect('ticket-detail-web', pk=pk)
    
    if request.method == 'POST':
        ticket.title = request.POST.get('title', ticket.title)
        ticket.description = request.POST.get('description', ticket.description)
        ticket.priority = request.POST.get('priority', ticket.priority)
        
        # Only agents and admins can update status
        if user.is_agent_role() or user.is_admin_role():
            ticket.status = request.POST.get('status', ticket.status)
        
        # Only admins can assign tickets
        if user.is_admin_role() and 'assigned_to' in request.POST:
            assigned_to_id = request.POST.get('assigned_to')
            if assigned_to_id:
                ticket.assigned_to = User.objects.get(pk=assigned_to_id)
            else:
                ticket.assigned_to = None
        
        ticket.save()
        messages.success(request, 'Ticket updated successfully!')
        return redirect('ticket-detail-web', pk=pk)
    
    context = {
        'ticket': ticket,
        'priority_choices': Ticket.PRIORITY_CHOICES,
        'status_choices': Ticket.STATUS_CHOICES,
        'agents': User.objects.filter(Q(role='agent') | Q(role='admin')) if user.is_admin_role() else None,
    }
    
    return render(request, 'tickets/ticket_update.html', context)

@login_required
def ticket_delete_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    
    if not request.user.is_admin_role():
        messages.error(request, "Only admins can delete tickets.")
        return redirect('ticket-detail-web', pk=pk)
    
    if request.method == 'POST':
        ticket.delete()
        messages.success(request, 'Ticket deleted successfully!')
        return redirect('ticket-list-web')
    
    return render(request, 'tickets/ticket_delete.html', {'ticket': ticket})

@login_required
def reports_view(request):
    days = int(request.GET.get('days', 7))
    start_date = timezone.now() - timedelta(days=days)
    
    user = request.user
    
    if user.is_admin_role():
        queryset = Ticket.objects.filter(created_at__gte=start_date)
    elif user.is_agent_role():
        queryset = Ticket.objects.filter(assigned_to=user, created_at__gte=start_date)
    else:
        queryset = Ticket.objects.filter(creator=user, created_at__gte=start_date)
    
    context = {
        'days': days,
        'total_tickets': queryset.count(),
        'opened': queryset.filter(status='open').count(),
        'in_progress': queryset.filter(status='in_progress').count(),
        'resolved': queryset.filter(status='resolved').count(),
        'closed': queryset.filter(status='closed').count(),
        'escalated': queryset.filter(status='escalated').count(),
        'high_priority': queryset.filter(priority='high').count(),
        'medium_priority': queryset.filter(priority='medium').count(),
        'low_priority': queryset.filter(priority='low').count(),
    }
    
    return render(request, 'tickets/reports.html', context)