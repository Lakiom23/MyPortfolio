from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse 
from pathlib import Path
import uuid
from django.core.validators import FileExtensionValidator
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import IntegrityError

#ruta para imagen de perfil
def user_profile_path(instance, filename):
    extension = Path(filename).suffix
    unique_id = uuid.uuid4().hex[:8]
    return f'user_{instance.user.id}/profile/profile_{unique_id}{extension}'

#ruta para cv
def user_cv_path(instance, filename):
    extension = Path(filename).suffix
    unique_id = uuid.uuid4().hex[:8]
    return f'user_{instance.user.id}/cv/cv_{unique_id}{extension}'

#ruta imagenes del proyecto
def project_image_path(instance, filename):
    extension = Path(filename).suffix
    unique_id = uuid.uuid4().hex[:8]
    return f'user_{instance.user.id}/projects/project_{unique_id}{extension}'

class UserProfile(models.Model):
    #Especialidad tipo de trabajo 
    SPECIALTY_CHOICES = [
        ('web_dev', 'Web Development'),
        ('backend', 'Backend Development'),
        ('frontend', 'Frontend Development'),
        ('fullstack', 'Full Stack Development'),
        ('data_sci', 'Data Science'),
        ('mobile_dev', 'Mobile Development'),
        ('devops', 'DevOps'),
        ('other', 'Other'),]
          
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    #informacion basica
    specialty = models.CharField(max_length=20, choices=SPECIALTY_CHOICES, blank=True)
    
    title = models.CharField(max_length=100, blank=True,verbose_name="Professional Title",help_text="Ej:, Full Stack Developer, Data Scientist")
    bio = models.TextField(max_length=800, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    profile_image = models.ImageField(upload_to=user_profile_path , null=True, blank=True)    

    #informacion para contactar
    phone = models.CharField(max_length=20, blank=True)
    email_public = models.EmailField(max_length=254, blank=True)
    address = models.CharField(max_length=255, blank=True)


    #curriculum
    curriculum = models.FileField(upload_to=user_cv_path, null=True, blank=True,validators=[FileExtensionValidator(['pdf'])])
    
    #configuracion de portafolio 
    is_portfolio_public = models.BooleanField(default=True)
        
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.specialty}"
    
    def get_absolute_url(self):
        return reverse('profile_detail', args=[str(self.user.username)])
    
    class Meta:
        verbose_name = "Perfil de usuario"
        verbose_name_plural = "Perfiles de usuarios"
    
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

