from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate , logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from .models import UserProfile, SocialNetwork, Skill, Project
from .forms import UserRegistrationForm, ProjectForm , ContactForm
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.core.mail import EmailMessage
from django.conf import settings
from django.http import HttpResponse,Http404 , FileResponse
from django.urls import reverse, NoReverseMatch
import io, segno, qrcode,logging , os
from PIL import Image

logger = logging.getLogger(__name__)

def home(request):
    # Perfiles públicos más recientes
    featured_profiles = UserProfile.objects.filter(
        is_portfolio_public=True
    ).select_related('user').order_by('-created_at')[:6]
    
    # Proyectos destacados
    featured_projects = Project.objects.filter(
        is_public=True,
        featured=True
    ).select_related('user').order_by('-created_at')[:4]
    
    # Proyectos recientes
    recent_projects = Project.objects.filter(
        is_public=True
    ).select_related('user').order_by('-created_at')[:4]
    
    context = {
        'featured_profiles': featured_profiles,
        'featured_projects': featured_projects,
        'recent_projects': recent_projects,
    }
    return render(request, 'home.html', context)

#registro de usuarios
def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)  # Crear perfil asociado
            username = form.cleaned_data.get('username')
            
            return redirect('login')
    else:
        
        form = UserRegistrationForm()
    return render(request, './autentificacion/register.html', {'form': form,})

#vista de login personalizada
def custom_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error = "Nombre de usuario o contraseña incorrectos."
            return render(request, './autentificacion/login.html', {'error': error})
    return render(request, './autentificacion/login.html')

#Vista de logout 
@login_required
def logout_view(request):
    logout(request)
    return redirect('home')


#Dashboard para el usuario 
@login_required
def dashboard(request):
 
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    my_projects = Project.objects.filter(user=request.user)
    my_skills = Skill.objects.filter(user=request.user)
    my_socials = SocialNetwork.objects.filter(user=request.user).order_by('order', 'platform')
    
    # Calcular estadísticas
    total_projects = my_projects.count()
    public_projects = my_projects.filter(is_public=True).count()
    featured_projects_count = my_projects.filter(featured=True).count()
    total_skills = my_skills.count()
    
    # Proyectos recientes (últimos 5)
    recent_projects = my_projects.order_by('-created_at')[:5]
    
    # Proyectos destacados para mostrar
    featured_projects_to_show = my_projects.filter(featured=True)[:3]
    
    context = {
        'user_profile': user_profile,
        'my_projects': my_projects,
        'recent_projects': recent_projects,
        'my_skills': my_skills,
        'my_socials': my_socials,
        'total_projects': total_projects,
        'public_projects': public_projects,
        'featured_projects': featured_projects_count,  # Cambiado el nombre para evitar confusión
        'featured_projects_to_show': featured_projects_to_show,  # Para mostrar en la sección
        'total_skills': total_skills,
    }
    return render(request, './autentificacion/dashboard.html', context)

# Editar perfil de usuario
@login_required
def profile_edit(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    
    if request.method == 'POST':
        # Procesar formulario de perfil
        specialty = request.POST.get('specialty')
        title = request.POST.get('title')
        bio = request.POST.get('bio')
        birth_date = request.POST.get('birth_date')
        phone = request.POST.get('phone')
        email_public = request.POST.get('email_public')
        address = request.POST.get('address')
        is_portfolio_public = request.POST.get('is_portfolio_public') == 'on'
        
        # Actualizar campos
        user_profile.specialty = specialty
        user_profile.title = title
        user_profile.bio = bio
        user_profile.birth_date = birth_date
        user_profile.phone = phone
        user_profile.email_public = email_public
        user_profile.address = address
        user_profile.is_portfolio_public = is_portfolio_public
        
        # Procesar imagen de perfil si se subió
        if 'profile_image' in request.FILES:
            user_profile.profile_image = request.FILES['profile_image']
        
        # Procesar CV si se subió
        if 'curriculum' in request.FILES:
            user_profile.curriculum = request.FILES['curriculum']
        
        user_profile.save()
        messages.success(request, 'Perfil actualizado correctamente.')
        return redirect('dashboard')
    
    context = {
        'user_profile': user_profile,
    }
    return render(request, './perfil/profile_edit.html', context)

# Vista para eliminar imagen de perfil
@login_required
def profile_image_delete(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    
    if user_profile.profile_image:
        user_profile.profile_image.delete(save=False)
        user_profile.profile_image = None
        user_profile.save()
        messages.success(request, 'Imagen de perfil eliminada.')
    
    return redirect('profile_edit')

# Vista para eliminar CV
@login_required
def curriculum_delete(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    
    if user_profile.curriculum:
        user_profile.curriculum.delete(save=False)
        user_profile.curriculum = None
        user_profile.save()
        messages.success(request, 'CV eliminado.')
    
    return redirect('profile_edit')

#lista de proyectos del usuario 
def project_list(request):
    page = request.GET.get('page', 1)
    results_per_page = 6
    
    projects = Project.objects.filter(user=request.user).order_by('-created_at')
    
    paginator = Paginator(projects, results_per_page)
    try:
        projects_page = paginator.page(page)
    except PageNotAnInteger:
        projects_page = paginator.page(1)
    except EmptyPage:
        projects_page = paginator.page(paginator.num_pages)
        
    context = {
        'projects_page': projects_page,
    }
    return render(request, './proyectos/project_list.html', context)
    
#crear un nuevo proyecto
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save(commit=False)
            project.user = request.user
            project.save()
            messages.success(request, 'Proyecto creado correctamente.')
            return redirect('project_list')
        else:
            error = "Por favor corrija los errores en el formulario."
            return render(request, './proyectos/project_form.html', {'form': form, 'error': error})
    else:
        form = ProjectForm()
    context = {
        'form': form,
        'action': 'Crear'
    }
    return render(request,'./proyectos/project_form.html', context)   

#editar proyecto 
@login_required
def project_edit(request, project_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proyecto actualizado correctamente.')
            return redirect('project_list')
        else:
            error = "Por favor corrija los errores en el formulario."
            return render(request, './proyectos/project_form.html', {'form': form, 'error': error})
        
    else:
        form = ProjectForm(instance=project)
        
    context ={
        'form' : form,
        'action': 'Editar',
    }
    return render(request, './proyectos/project_form.html',context)

#Eliminar proyecto
@login_required
def project_delete(request, project_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Proyecto eliminado correctamente.')
        return redirect('project_list')
    
    context = {
        project: project,
    }
    return render(request , './proyectos/project_confirm_delete.html',context)

#Detalles del proyecto
@login_required
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    context = {
        'project': project,
    }
    return render(request, './proyectos/project_detail.html', context)

#getion de habilidaes 

#lista de habilidades del usuario
@login_required
def skill_list(request):
    skills = Skill.objects.filter(user = request.user).order_by('order','name')
    
    context = {
        'skills': skills,
    }
    return  render(request, './habilidades/skill_list.html', context)

#crear una nueva habilidad
@login_required
def skill_create(request):
    
    if request.method == 'POST':
        name =  request.POST.get('name')
        description = request.POST.get('description')
        order = request.POST.get('order',0)
        #verificar que no exita una habilidad repetida
        if name and name.strip():
        
            existing_skill = Skill.objects.filter(
                user=request.user,
                name__iexact=name.strip()
            ).first()
            
            if existing_skill:
                error = "Ya existe una habilidad con ese nombre."
                return render(request, './habilidades/skill_form.html', {'error': error})
            else:
                skill = Skill.objects.create(
                    user=request.user,
                    name=name.strip(),
                    description=description.strip() if description else '',
                    order=order or 0
                )
                messages.success(request, 'Habilidad creada correctamente.')
                return redirect('skill_list')
    else:
        messages.error(request, 'El nombre de la habilidad es obligatorio.')
    
    last_skill = Skill.objects.filter(user = request.user).order_by('-order').first()
    next_order = (last_skill.order + 1) if last_skill else 0
    
    context ={
        'next_order': next_order,

    }
    
    return render(request,'./habilidades/skill_form.html',context)

#editar habilidad
@login_required
def skill_edit(request, skill_id):
    """Editar habilidad existente"""
    skill = get_object_or_404(Skill, id=skill_id, user=request.user)
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        order = request.POST.get('order', 0)
        
        # Validaciones
        if not name:
            messages.error(request, 'El nombre de la habilidad es requerido.')
        else:
            # Verificar duplicados (excluyendo la habilidad actual)
            existing_skill = Skill.objects.filter(
                user=request.user, 
                name__iexact=name
            ).exclude(id=skill_id).first()
            
            if existing_skill:
                messages.error(request, f'Ya tienes una habilidad llamada "{name}".')
            else:
                # Actualizar la habilidad
                skill.name = name
                skill.description = description
                skill.order = int(order) if order else 0
                skill.save()
                
                messages.success(request, f'Habilidad "{skill.name}" actualizada correctamente.')
                return redirect('skill_list')
    
    # Siempre retornar el template (tanto para GET como POST con errores)
    context = {
        'skill': skill,
        'action': 'Editar',
    }
    return render(request, './habilidades/skill_form.html', context)
    
#elimnar habilidad    
@login_required   
def skill_delete(request,skill_id):
    skill = get_object_or_404(Skill, id=skill_id, user=request.user)
    if request.method == 'POST':
        skill_name = skill.name
        skill.delete()
        messages.success(request, f'Habilidad "{skill_name}" eliminada correctamente.')
        return redirect('skill_list')
        
    context = {
        'skill' : skill
    }
    return render(request, './habilidades/skill_confirm_delete.html', context)

##getion masiva de habilidades
@login_required
def skill_manage(request):
    # inicializar para evitar UnboundLocalError en GET
    skills_text = ''

    if request.method == 'POST':
        skills_text = request.POST.get('skills_text', '').strip()

        if skills_text:
            skills_added = 0
            skills_duplicated = 0

            # por cada linea de texto 
            for line in skills_text.split('\n'):
                name = line.strip()
                if not name:
                    continue

                existing_skill = Skill.objects.filter(
                    user=request.user,
                    name__iexact=name
                ).first()

                if not existing_skill:
                    Skill.objects.create(
                        user=request.user,
                        name=name,
                        description='',
                        order=0,
                    )
                    skills_added += 1
                else:
                    skills_duplicated += 1

            if skills_added > 0:
                messages.success(request, f'Se agregaron {skills_added} habilidades.')
            if skills_duplicated > 0:
                messages.warning(request, f'Se omitieron {skills_duplicated} habilidades duplicadas.')

            return redirect('skill_list')
        else:
            messages.error(request, 'Por favor ingrese al menos una habilidad.')

    # Datos para renderizar el template (GET o POST con errores)
    user_skills = Skill.objects.filter(user=request.user).order_by('order', 'name')
    last_skill = user_skills.order_by('-order').first()
    next_order = (last_skill.order + 1) if last_skill else 0

    context = {
        'skills_text': skills_text,
        'user_skills': user_skills,
        'skills_count': user_skills.count(),
        'next_order': next_order,
    }

    return render(request, './habilidades/skill_manage.html', context)

#vista del portfolio publico

#vita pulbica del portfolrequestio
def portfolio_public_view(request,username):
    
    user = get_object_or_404(User,username=username)
    
    profile = get_object_or_404(UserProfile,user=user)
    if not profile.is_portfolio_public:
        messages.error(request, 'El portafolio de este usuario no está disponible públicamente.')
        return redirect('home')
    
    featured_projects = Project.objects.filter(
        user=user,
        is_public=True,
        featured=True
    ).order_by('-end_date', '-created_at')[:6]

    skills = Skill.objects.filter(user=user).order_by('order', 'name')[:20]
    social_networks = SocialNetwork.objects.filter(user=user, is_public=True)
    
    context = {
        
        'portfolio_user': user,
        'profile': profile,
        'projects': featured_projects,
        'skills': skills,
        'social_networks': social_networks,
        
    }
    return render(request, './publico/portfolio_public.html', context)


#lista de projectos publicos
def user_projects(request,username):
    portfolio_user = get_object_or_404(User, username = username)
    qs = Project.objects.filter(user=portfolio_user, is_public=True).order_by('-end_date', '-created_at')

    page = request.GET.get('page', 1)
    per_page = 8
    paginator = Paginator(qs, per_page)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    context = {
        'portfolio_user': portfolio_user,
        'page_obj': page_obj,
    }
    return render(request, './publico/user_projects.html', context)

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

#redes sociales 
@login_required
def social_list(request):
    socials = SocialNetwork.objects.filter(user=request.user).order_by('order', 'platform')
    return render(request, './redessociales/social_list.html', {'socials': socials})

@login_required
def social_create(request):
    if request.method == 'POST':
        platform = request.POST.get('platform')
        url = request.POST.get('url', '').strip()
        username = request.POST.get('username', '').strip()
        is_public = request.POST.get('is_public') == 'on'
        order = request.POST.get('order', 0)

        if not platform or not url:
            messages.error(request, 'Plataforma y URL son requeridos.')
        else:
            existing = SocialNetwork.objects.filter(user=request.user, platform=platform).first()
            if existing:
                messages.error(request, 'Ya tienes esa plataforma registrada. Edita la existente o elige otra.')
            else:
                SocialNetwork.objects.create(
                    user=request.user,
                    platform=platform,
                    url=url,
                    username=username,
                    is_public=is_public,
                    order=int(order) if order else 0
                )
                messages.success(request, 'Red social agregada correctamente.')
                return redirect('social_list')

    context = {
        'action': 'Crear',
        'platform_choices': SocialNetwork.PLATFORM_CHOICES,
    }
    return render(request, './redessociales/social_form.html', context)

@login_required
def social_edit(request, social_id):
    social = get_object_or_404(SocialNetwork, id=social_id, user=request.user)

    if request.method == 'POST':
        platform = request.POST.get('platform')
        url = request.POST.get('url', '').strip()
        username = request.POST.get('username', '').strip()
        is_public = request.POST.get('is_public') == 'on'
        order = request.POST.get('order', 0)

        if not platform or not url:
            messages.error(request, 'Plataforma y URL son requeridos.')
        else:
            existing = SocialNetwork.objects.filter(user=request.user, platform=platform).exclude(id=social_id).first()
            if existing:
                messages.error(request, 'Ya existe esa plataforma para tu cuenta.')
            else:
                social.platform = platform
                social.url = url
                social.username = username
                social.is_public = is_public
                social.order = int(order) if order else 0
                social.save()
                messages.success(request, 'Red social actualizada correctamente.')
                return redirect('social_list')

    context = {
        'social': social,
        'action': 'Editar',
        'platform_choices': SocialNetwork.PLATFORM_CHOICES,
    }
    return render(request, './redessociales/social_form.html', context)

@login_required
def social_delete(request, social_id):
    social = get_object_or_404(SocialNetwork, id=social_id, user=request.user)
    if request.method == 'POST':
        name = social.get_platform_display()
        social.delete()
        messages.success(request, f'Red social "{name}" eliminada.')
        return redirect('social_list')

    return render(request, './redessociales/social_confirm_delete.html', {'social': social})

#contacto
def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            subject = data.get('subject') or f"Mensaje desde MiPortfolio: {data.get('name')}"
            body = (
                f"Nombre: {data.get('name')}\n"
                f"Email: {data.get('email')}\n"
                f"Teléfono: {data.get('phone') or '-'}\n\n"
                f"Mensaje:\n{data.get('message')}\n"
            )
            to_email = getattr(settings, 'CONTACT_EMAIL', None)
            if not to_email:
                messages.error(request, "No está configurado el correo receptor. Contacta al administrador.")
                return redirect('contact')

            email = EmailMessage(subject=subject, body=body, to=[to_email])
            # poner el correo del remitente en Reply-To para que puedas responder directamente
            email.extra_headers = {'pcgameryunpocomas@gmail.com': data.get('email')}
            try:
                email.send(fail_silently=False)
                messages.success(request, "Gracias — tu mensaje fue enviado correctamente.")
                return redirect('contact')
            except Exception as e:
                messages.error(request, "Error al enviar el mensaje. Intenta más tarde.")
    else:
        form = ContactForm()

    return render(request, './contacto/contact.html', {'form': form})

    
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