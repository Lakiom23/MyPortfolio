from django.db import models
from django.contrib.auth.models import User

class Skill(models.Model):
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(max_length=50)
    description = models.TextField(max_length=300, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']
        unique_together = ('user', 'name')
        verbose_name = "Habilidad"
        verbose_name_plural = "Habilidades"
        
    def __str__(self):
        return f"{self.user.username} - {self.name}"
# Create your models here.
