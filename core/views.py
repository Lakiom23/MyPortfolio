from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from portfolio.models import UserProfile
from skills.models  import Skill
from projects.models import Project
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponse,Http404 , FileResponse
from django.urls import reverse, NoReverseMatch
import io, segno, qrcode,logging , os

logger = logging.getLogger(__name__)

# Create your views here.

# Vista para eliminar imagen de perfil
@login_required
def profile_image_delete(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    
    if user_profile.profile_image:
        user_profile.profile_image.delete(save=False)
        user_profile.profile_image = None
        user_profile.save()
        messages.success(request, 'Imagen de perfil eliminada.')
    
    return redirect('accounts:profile_edit')

# Vista para eliminar CV
@login_required
def curriculum_delete(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    
    if user_profile.curriculum:
        user_profile.curriculum.delete(save=False)
        user_profile.curriculum = None
        user_profile.save()
        messages.success(request, 'CV eliminado.')
    
    return redirect('accounts:profile_edit')

#buscador de portafolios publicos
def search_portfolio(request):
    query = request.GET.get('q', '')
    page = request.GET.get('page', 1)
    results_per_page = 8
    
    users_with_public_portfolios = User.objects.filter(
        userprofile__is_portfolio_public=True
    )
    
    if query:
        results = users_with_public_portfolios.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(userprofile__title__icontains=query) |
            Q(userprofile__bio__icontains=query) |
            Q(skills__name__icontains=query) |
            Q(projects__title__icontains=query) |
            Q(projects__technologies__icontains=query)
        ).distinct().order_by('-date_joined')  # Ordenar por fecha de registro (más recientes primero)
    else:
        # Sin query, mostrar los más recientes
        results = users_with_public_portfolios.order_by('-date_joined')
    
    # Preparar datos para cada resultado
    results_with_stats = []
    for user in results:
        public_projects_count = Project.objects.filter(user=user, is_public=True).count()
        skills_count = Skill.objects.filter(user=user).count()
        top_skills = Skill.objects.filter(user=user).order_by('order', 'name')[:6]
        
        results_with_stats.append({
            'user': user,
            'public_projects_count': public_projects_count,
            'skills_count': skills_count,
            'top_skills': top_skills,
        })
    
    # Paginación
    paginator = Paginator(results_with_stats, results_per_page)
    
    try:
        results_page = paginator.page(page)
    except PageNotAnInteger:
        results_page = paginator.page(1)
    except EmptyPage:
        results_page = paginator.page(paginator.num_pages)
    
    context = {
        'results_page': results_page,
        'query': query,
        'results_count': paginator.count,
    }
    return render(request, './publico/search_portfolios.html', context)


#busqueda de proyectos
def search_projects(request):
    query = request.GET.get('q', '')
    technology_filter = request.GET.get('technology', '')
    project_type_filter = request.GET.get('project_type', '')
    page = request.GET.get('page', 1)
    results_per_page = 8

    # Proyectos públicos base - ordenar por fecha de creación (más recientes primero)
    projects = Project.objects.filter(is_public=True).select_related('user', 'user__userprofile').order_by('-created_at')

    # Aplicar filtros
    if query:
        projects = projects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(technologies__icontains=query) |
            Q(user__username__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query)
        )

    if technology_filter:
        projects = projects.filter(technologies__icontains=technology_filter)

    if project_type_filter:
        projects = projects.filter(project_type=project_type_filter)

    # Ordenar por destacados y fecha
    projects = projects.order_by('-featured', '-created_at')

    # Obtener tecnologías únicas para el filtro
    all_technologies = Project.objects.filter(is_public=True).values_list('technologies', flat=True)
    unique_technologies = set()
    for tech_string in all_technologies:
        if tech_string:
            technologies = [tech.strip() for tech in tech_string.split(',')]
            unique_technologies.update(technologies)

    # Preparar datos para el template
    projects_with_details = []
    for project in projects:
        projects_with_details.append({
            'project': project,
            'technologies_list': project.get_technology_list()[:8],
        })

    # Paginación
    paginator = Paginator(projects_with_details, results_per_page)

    try:
        projects_page = paginator.page(page)
    except PageNotAnInteger:
        projects_page = paginator.page(1)
    except EmptyPage:
        projects_page = paginator.page(paginator.num_pages)

    context = {
        'projects_page': projects_page,
        'query': query,
        'technology_filter': technology_filter,
        'project_type_filter': project_type_filter,
        'unique_technologies': sorted(unique_technologies),
        'project_type_choices': Project.PROJECT_TYPE_CHOICES,
        'results_count': paginator.count,
    }
    return render(request, './publico/search_projects.html', context)

# Generar código QR en PNG/SVG/JPG para el portafolio público
def portfolio_qr(request, username):
    fmt = request.GET.get('fmt', 'svg').lower()
    download = request.GET.get('download') == '1'

    # resolver URL del portafolio de forma tolerante
    try:
        profile_path = reverse('portfolio_public', args=[username])
    except NoReverseMatch:
        try:
            profile_path = reverse('portfolio_public_view', args=[username])
        except NoReverseMatch:
            profile_path = f'/portfolio/{username}/'
            logger.debug('reverse() falló para portfolio_public; usando fallback %s', profile_path)

    url = request.build_absolute_uri(profile_path)

    # SVG (vectorial)
    if fmt == 'svg':
        qr = segno.make(url)
        buf = io.BytesIO()
        qr.save(buf, kind='svg', xmldecl=False)
        buf.seek(0)
        resp = HttpResponse(buf.getvalue(), content_type='image/svg+xml')
        if download:
            resp['Content-Disposition'] = f'attachment; filename="portfolio-{username}-qr.svg"'
        return resp

    # Raster (PNG / JPEG)
    qr_obj = qrcode.QRCode(box_size=10, border=3)
    qr_obj.add_data(url)
    qr_obj.make(fit=True)
    img = qr_obj.make_image(fill_color="black", back_color="white").convert("RGB")

    buf = io.BytesIO()
    if fmt in ('jpg', 'jpeg'):
        img.save(buf, format='JPEG', quality=95)
        content_type = 'image/jpeg'
        filename = f'portfolio-{username}-qr.jpg'
    else:
        img.save(buf, format='PNG')
        content_type = 'image/png'
        filename = f'portfolio-{username}-qr.png'

    buf.seek(0)
    resp = HttpResponse(buf.getvalue(), content_type=content_type)
    if download:
        resp['Content-Disposition'] = f'attachment; filename="{filename}"'
    return resp

#descargar curriculum
def curriculum_download(request, username):

    user_obj = get_object_or_404(User, username=username)
    profile = getattr(user_obj, 'userprofile', None)
    if not profile or not profile.curriculum:
        raise Http404("No existe currículum para este usuario.")
    file_field = profile.curriculum
    filename = os.path.basename(file_field.name)
    response = FileResponse(file_field.open('rb'), as_attachment=True, filename=filename)
    return response

