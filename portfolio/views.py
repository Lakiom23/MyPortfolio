from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile
from socials.models import SocialNetwork
from skills.models  import Skill
from projects.models import Project
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
import logging 
from django.db.models import Q


logger = logging.getLogger(__name__)

def home(request):
    # Perfiles públicos más recientes
    featured_profiles = UserProfile.objects.filter(
        is_portfolio_public=True
    ).select_related('user').order_by('-created_at')[:6]
    
    # Proyectos destacados (query base)
    featured_qs = Project.objects.filter(
        is_public=True,
        featured=True
    ).select_related('user').order_by('-created_at')
    featured_projects = featured_qs[:6]

    # Evitar duplicados: ids de los destacados ya seleccionados
    featured_ids = list(featured_qs.values_list('id', flat=True)[:6])

    # Proyectos recientes (excluir los destacados)
    recent_projects = Project.objects.filter(
        is_public=True
    ).exclude(id__in=featured_ids).select_related('user').order_by('-created_at')[:6]
    
    context = {
        'featured_profiles': featured_profiles,
        'featured_projects': featured_projects,
        'recent_projects': recent_projects,
    }
    return render(request, 'home.html', context)


#vista del portfolio publico

#vita pulbica del portfolrequestio
def portfolio_public_view(request,username):
    
    user = get_object_or_404(User,username=username)
    
    profile = get_object_or_404(UserProfile,user=user)
    if not profile.is_portfolio_public:
        messages.error(request, 'El portafolio de este usuario no está disponible públicamente.')
        return redirect('home')
    
    # Obtener hasta 6 proyectos: primero los destacados, si son menos de 6
    # completar con los últimos proyectos públicos del usuario
    featured_qs = Project.objects.filter(
        user=user,
        is_public=True,
        featured=True
    ).order_by('-end_date', '-created_at')
    featured_projects = list(featured_qs[:6])
    if len(featured_projects) < 6:
        needed = 6 - len(featured_projects)
        exclude_ids = [p.id for p in featured_projects]
        extra_qs = Project.objects.filter(user=user, is_public=True).exclude(id__in=exclude_ids).order_by('-end_date', '-created_at')[:needed]
        projects = featured_projects + list(extra_qs)
    else:
        projects = featured_projects

    skills = Skill.objects.filter(user=user).order_by('order', 'name')[:20]
    social_networks = SocialNetwork.objects.filter(user=user, is_public=True)
    
    context = {
        'portfolio_user': user,
        'profile': profile,
        'projects': projects,
        'skills': skills,
        'social_networks': social_networks,
    }
    return render(request, './publico/portfolio_public.html', context)



def user_projects(request, username):
    # 1. Obtener el usuario cuyo portafolio estamos viendo
    portfolio_user = get_object_or_404(User, username=username)

    # 2. Parámetros de búsqueda / filtro (obtenidos de la URL)
    query = request.GET.get('q', '').strip()
    technology_filter = request.GET.get('technology', '').strip()
    project_type_filter = request.GET.get('project_type', '').strip()
    page = request.GET.get('page', 1)
    per_page = 6 # Manteniendo tu valor original

    # 3. Base: Proyectos Públicos del usuario
    projects = Project.objects.filter(user=portfolio_user, is_public=True)

    # 4. Aplicar Búsqueda Libre (Query)
    if query:
        projects = projects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(technologies__icontains=query)
        )

    # 5. Aplicar Filtros Opcionales
    if technology_filter:
        # Nota: El filtro de tecnología se basa en la cadena de tecnologías
        projects = projects.filter(technologies__icontains=technology_filter)
    if project_type_filter:
        projects = projects.filter(project_type=project_type_filter)

    # 6. Ordenar: Destacados primero, luego por fecha de finalización/creación
    projects = projects.order_by('-featured', '-end_date', '-created_at')

    # 7. Obtener tecnologías únicas (para el select de filtro)
    # Se recomienda obtener las tecnologías de TODOS los proyectos del usuario (públicos o no)
    # o solo de los públicos si quieres que el filtro sea más relevante. Usaremos solo públicos.
    all_public_technologies = Project.objects.filter(user=portfolio_user, is_public=True).values_list('technologies', flat=True)
    unique_technologies = set()
    for tech_string in all_public_technologies:
        if tech_string:
            unique_technologies.update([t.strip() for t in tech_string.split(',') if t.strip()])
    
    # 8. Paginación
    paginator = Paginator(projects, per_page)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    # 9. Contexto
    context = {
        'portfolio_user': portfolio_user,
        'page_obj': page_obj,  # Cambiamos projects_page por page_obj para mantener tu nomenclatura original
        
        # Parámetros de filtro/búsqueda para mantener el estado en la paginación/links
        'query': query,
        'technology_filter': technology_filter,
        'project_type_filter': project_type_filter,
        
        'unique_technologies': sorted(unique_technologies),
        # Asumiendo que las opciones de tipo de proyecto se definen en el modelo Project
        'project_type_choices': getattr(Project, 'PROJECT_TYPE_CHOICES', []),
    }
    
    return render(request, './publico/user_projects.html', context)