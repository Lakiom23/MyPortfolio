from django.urls import path
from . import views

app_name = 'contact'

urlpatterns = [
       #contacto
    path('', views.contact , name = 'contact'),
    
]