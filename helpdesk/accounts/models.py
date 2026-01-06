from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('agent', 'Agent'),
        ('admin', 'Admin'),
    ]
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    phone = models.CharField(max_length=15, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def nameEmail(self):
        return f"{self.first_name} {self.last_name} - {self.email}"
    
    def is_admin_role(self):
        return self.role == 'admin' or self.is_superuser
    
    def is_agent_role(self):
        return self.role == 'agent' or self.is_admin_role()
    
    def is_user_role(self):
        return self.role == 'user'