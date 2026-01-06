from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta
from .models import Ticket
from django.contrib.auth import get_user_model

User = get_user_model()

@shared_task
def check_ticket_escalations():
    """
    Periodic task to check for tickets that need escalation
    """
    escalation_timeframes = settings.ESCALATION_TIMEFRAMES
    now = timezone.now()
    escalated_count = 0
    
    # Get all open or in-progress tickets that are not already escalated
    tickets = Ticket.objects.filter(
        status__in=['open', 'in_progress']
    ).exclude(status='escalated')
    
    for ticket in tickets:
        priority_hours = escalation_timeframes.get(ticket.priority, 24)
        time_threshold = timedelta(hours=priority_hours)
        time_since_update = now - ticket.updated_at
        
        if time_since_update >= time_threshold:
            escalate_ticket.delay(ticket.id)
            escalated_count += 1
    
    return f"Checked {tickets.count()} tickets, escalated {escalated_count}"

@shared_task
def escalate_ticket(ticket_id):
    """
    Escalate a specific ticket and send notifications
    """
    try:
        ticket = Ticket.objects.get(id=ticket_id)
        
        # Update ticket status
        ticket.status = 'escalated'
        ticket.escalated_at = timezone.now()
        ticket.save()
        
        # Send email to creator
        send_escalation_email(
            ticket.creator.email,
            ticket,
            f"Your ticket #{ticket.id} has been escalated"
        )
        
        # Send email to all admins
        admins = User.objects.filter(role='admin')
        for admin in admins:
            send_escalation_email(
                admin.email,
                ticket,
                f"Ticket #{ticket.id} has been escalated and requires attention"
            )
        
        # Send email to assigned agent if exists
        if ticket.assigned_to:
            send_escalation_email(
                ticket.assigned_to.email,
                ticket,
                f"Ticket #{ticket.id} assigned to you has been escalated"
            )
        
        return f"Ticket #{ticket_id} escalated successfully"
    
    except Ticket.DoesNotExist:
        return f"Ticket #{ticket_id} not found"

def send_escalation_email(recipient_email, ticket, subject):
    """
    Helper function to send escalation emails
    """
    message = f"""
    Ticket Escalation Alert
    
    Ticket ID: #{ticket.id}
    Title: {ticket.title}
    Priority: {ticket.get_priority_display()}
    Status: {ticket.get_status_display()}
    Created by: {ticket.creator.get_full_name() or ticket.creator.username}
    Created at: {ticket.created_at.strftime('%Y-%m-%d %H:%M:%S')}
    Last updated: {ticket.updated_at.strftime('%Y-%m-%d %H:%M:%S')}
    
    Description:
    {ticket.description}
    
    Please take immediate action on this ticket.
    """
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient_email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Failed to send email to {recipient_email}: {str(e)}")