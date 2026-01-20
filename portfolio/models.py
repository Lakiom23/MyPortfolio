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
    
