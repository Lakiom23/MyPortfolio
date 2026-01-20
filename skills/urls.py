from django.urls import path
from . import views

app_name = 'skills'

urlpatterns = [
    path('', views.skill_list, name='skill_list'),
    path('create/', views.skill_create, name='skill_create'),
    path('manage/', views.skill_manage, name='skill_manage'),
    path('<int:skill_id>/edit/', views.skill_edit, name='skill_edit'),
    path('<int:skill_id>/delete/', views.skill_delete,name='skill_delete'),
]