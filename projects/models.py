from django.db import models 
from django.contrib.auth.models import User
import uuid
from pathlib import Path
from portfolio.models import project_image_path

# Create your models here.
class Project(models.Model):
    
    PROJECT_TYPE_CHOICES = [
        ( 'web ', 'Aplicacion web'),
        ( 'mobile ', 'Aplicacion movil'),
        ( 'data_science ', 'Ciencia de datos'),
        ( 'desktop ', 'Aplicacion de escritorio'),
        ( 'api', 'API'),
        ( 'game','juego'),
        ( 'other ', 'Otro'),
        ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=100)
    description = models.TextField(max_length=1000)
    project_type = models.CharField(max_length=20, choices=PROJECT_TYPE_CHOICES)
    link = models.URLField(max_length=200, blank=True)
    repository = models.URLField(max_length=200, blank=True)
    image = models.ImageField(upload_to=project_image_path, null=True, blank=True)
    technologies = models.CharField(max_length=255, blank=True, help_text="Tecnologias usadas separadas por comas")
    is_public = models.BooleanField(default=True)
    featured = models.BooleanField(default=False)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    #metadatos
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-featured', 'title']
        verbose_name = "Proyecto"
        verbose_name_plural = "Proyectos"
        
    def __str__(self):
        return f"{self.user.username} - {self.title}"
    
    def get_technology_list(self):
        return [tech.strip() for tech in self.technologies.split(',') if tech.strip()]

