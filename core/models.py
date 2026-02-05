from django.db import models
import uuid

class SiteSettings(models.Model):
    """Global site settings"""
    site_name = models.CharField(max_length=200, default="Swiss Capital Guard & Trustees SA")
    tagline = models.CharField(max_length=300, default="Preserving Wealth. Protecting Legacies. Securing Futures.")
    phone = models.CharField(max_length=50, default="+41 216411280")
    email = models.EmailField(default="info@swiss-trustees.com")
    address = models.TextField(default="Avenue Gratta-Paille 2, 1018 Lausanne")
    location_title = models.CharField(max_length=100, default="Lausanne, Switzerland")
    
    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"
    
    def __str__(self):
        return self.site_name


class CoreValue(models.Model):
    """Core values/pillars of the company"""
    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50, blank=True, help_text="Icon class or name")
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return self.title


class Service(models.Model):
    """Services offered"""
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=50, blank=True)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return self.title


class TrustBenefit(models.Model):
    """Benefits of setting up a trust"""
    title = models.CharField(max_length=200)
    description = models.TextField()
    number = models.PositiveIntegerField(default=1)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    """Contact form submissions"""
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    subject = models.CharField(max_length=300)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.subject}"


class ChatSession(models.Model):
    """A chat session with a user"""
    session_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_interaction = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return str(self.session_id)


class ChatMessage(models.Model):
    """A single message in a chat session"""
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]
    
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.role} - {self.created_at}"
