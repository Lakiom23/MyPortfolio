from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    
    # Autenticación y páginas principales
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.custom_login, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Perfil
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/image/delete/', views.profile_image_delete, name='profile_image_delete'),
    path('profile/curriculum/delete/', views.curriculum_delete, name='curriculum_delete'),
    
    #Getion de proyectos
    path('projects',views.project_list, name='project_list'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/<int:project_id>/', views.project_detail, name='project_detail'),
    path('projects/<int:project_id>/edit/', views.project_edit, name='project_edit'),
    path('projects/<int:project_id>/delete/', views.project_delete, name='project_delete'),
    
    #Gestion de habilidades
    path('skills/', views.skill_list, name='skill_list'),
    path('skills/create/', views.skill_create, name='skill_create'),
    path('skills/manage/', views.skill_manage, name='skill_manage'),
    path('skills/<int:skill_id>/edit/', views.skill_edit, name='skill_edit'),
    path('skills/<int:skill_id>/delete/', views.skill_delete, name='skill_delete'),
    
    
    #vista portfolio publico
    path('user/<str:username>/projects/', views.user_projects, name='user_projects'),
    path('portfolio/<str:username>/', views.portfolio_public_view, name='portfolio_public'),
    
    #busqueda portafolio,proyectos
    path('search/', views.search_portfolio, name='search_portfolios'),
    path('search/projects/', views.search_projects, name='search_projects'),
    
    # Social networks
    path('socials/', views.social_list, name='social_list'),
    path('socials/create/', views.social_create, name='social_create'),
    path('socials/<int:social_id>/edit/', views.social_edit, name='social_edit'),
    path('socials/<int:social_id>/delete/', views.social_delete, name='social_delete'),
    
    #contacto
    path('contact/', views.contact , name = 'contact'),
    
    #generar qr
    path('qr/<str:username>/', views.portfolio_qr, name='portfolio_qr'),  # opcional
    
    #curriculum
    path('portfolio/<str:username>/cv/download/', views.curriculum_download, name='curriculum_download'),
    
]
