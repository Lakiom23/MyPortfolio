from django.urls import path
from . import views

app_name = 'socials'

urlpatterns = [    
    # Social networks
    path('', views.social_list, name='social_list'),
    path('create/', views.social_create, name='social_create'),
    path('<int:social_id>/edit/', views.social_edit, name='social_edit'),
    path('<int:social_id>/delete/', views.social_delete, name='social_delete'),
    ]