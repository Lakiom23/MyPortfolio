from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [ 
    
    # elimnar dats del perfil
    path('profile/image/delete/', views.profile_image_delete, name='profile_image_delete'),
    path('profile/curriculum/delete/', views.curriculum_delete, name='curriculum_delete'),    #busqueda portafolio,proyectos
    path('search/', views.search_portfolio, name='search_portfolios'),
    path('search/projects/', views.search_projects, name='search_projects'),
    #generar qr
    path('qr/<str:username>/', views.portfolio_qr, name='portfolio_qr'),
    #curriculum
    path('portfolio/<str:username>/cv/download/', views.curriculum_download, name='curriculum_download'),
    
    ]