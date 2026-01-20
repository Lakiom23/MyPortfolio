from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    
    # Autenticación y páginas principales
    path('', views.home, name='home'),    
     #vista portfolio publico
    path('user/<str:username>/projects/', views.user_projects, name='user_projects'),
    path('portfolio/<str:username>/', views.portfolio_public_view, name='portfolio_public'),
 
]
