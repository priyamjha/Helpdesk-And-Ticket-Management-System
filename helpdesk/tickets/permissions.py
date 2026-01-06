from rest_framework import permissions

class IsTicketCreatorOrAgent(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Admins have full access
        if request.user.is_admin_role():
            return True
        
        # Agents can access assigned tickets
        if request.user.is_agent_role() and obj.assigned_to == request.user:
            return True
        
        # Users can only access their own tickets
        if request.user.is_user_role() and obj.creator == request.user:
            return True
        
        return False

class CanAssignTicket(permissions.BasePermission):
    def has_permission(self, request, view):
        # Only admins can assign tickets
        return request.user.is_admin_role()

class CanUpdateTicketStatus(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Admins can always update
        if request.user.is_admin_role():
            return True
        
        # Agents can update tickets assigned to them
        if request.user.is_agent_role() and obj.assigned_to == request.user:
            return True
        
        return False