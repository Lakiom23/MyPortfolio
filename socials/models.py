from django.db import models
from django.contrib.auth.models import User
# Create your models here.
#redes
class SocialNetwork(models.Model):

    PLATFORM_CHOICES = [
        ('github', 'GitHub'),
        ('linkedin', 'LinkedIn'),
        ('twitter', 'Twitter'),
        ('facebook', 'Facebook'),
        ('instagram', 'Instagram'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE ,related_name='social_networks')
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    url = models.URLField(max_length=200)
    username = models.CharField(max_length=50, blank=True)
    is_public = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order' , 'platform']
        unique_together = ('user', 'platform')
        verbose_name = "Red Social"
        verbose_name_plural = "Redes Sociales"
        
    def __str__(self):
        return f"{self.user.username} - {self.platform}"
    


