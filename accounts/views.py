from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import datetime


#Importacion modelos/ forms desde portfolio
from portfolio.models import UserProfile 
from socials.models import SocialNetwork
from portfolio.forms import UserRegistrationForm
from skills.models import Skill
from projects.models import Project
from .forms import CustomPasswordChangeForm

# Create your views here.

# límites de subida
IMAGE_MAX_SIZE = 5 * 1024 * 1024      # 2 MB
CV_MAX_SIZE = 5 * 1024 * 1024         # 5 MB
ALLOWED_CV_TYPES = {
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
}


#registro de usuarios
def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)  # Crear perfil asociado
            username = form.cleaned_data.get('username')
            
            return redirect('accounts:login')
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
        birth_date_raw = request.POST.get('birth_date')
        phone = request.POST.get('phone')
        email_public = request.POST.get('email_public')
        address = request.POST.get('address')
        is_portfolio_public = request.POST.get('is_portfolio_public') == 'on'
        
        # Actualizar campos
        user_profile.specialty = specialty
        user_profile.title = title
        user_profile.bio = bio
        
        #manejar birth_date
        
        if birth_date_raw == '' :
            user_profile.birth_date = None
        else:
            try:
                user_profile.birth_date = datetime.strptime(birth_date_raw, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, 'Formato de fecha inválido. Use YYYY-MM-DD.')
                return render(request, './perfil/profile_edit.html', {'user_profile': user_profile})

        user_profile.phone = phone
        user_profile.email_public = email_public
        user_profile.address = address
        user_profile.is_portfolio_public = is_portfolio_public
        
        # Procesar imagen de perfil si se subió
        if 'profile_image' in request.FILES:
            uploaded_image = request.FILES['profile_image']
            # Verificar tipo básico y tamaño
            content_type = uploaded_image.content_type or ''
            if not content_type.startswith('image/'):
                messages.error(request, 'El archivo de imagen no es un formato de imagen válido.')
            elif uploaded_image.size > IMAGE_MAX_SIZE:
                messages.error(request, f'La imagen es demasiado grande (máx {int(IMAGE_MAX_SIZE/1024/1024)} MB).')
                return render(request, './perfil/profile_edit.html', {'user_profile': user_profile})
            else:
                try:
                    user_profile.profile_image = uploaded_image
                except Exception as exc:
                    messages.error(request, 'No se pudo cargar la imagen de perfil.')

        # Procesar CV si se subió
        if 'curriculum' in request.FILES:
            uploaded_cv = request.FILES['curriculum']
            cv_type = uploaded_cv.content_type or ''
            if cv_type not in ALLOWED_CV_TYPES:
                messages.error(request, 'Formato de currículum no válido. Use PDF o DOC/DOCX.')
            elif uploaded_cv.size > CV_MAX_SIZE:
                messages.error(request, f'El currículum es demasiado grande (máx {int(CV_MAX_SIZE/1024/1024)} MB).')
                return render(request, './perfil/profile_edit.html', {'user_profile': user_profile})
            else:
                try:
                    user_profile.curriculum = uploaded_cv
                except Exception as exc:
                    messages.error(request, 'No se pudo cargar el currículum.')

        # Guardar y controlar errores
        try:
            user_profile.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('accounts:dashboard')
        except Exception as exc:
            messages.error(request, 'Ocurrió un error al guardar el perfil. Intenta nuevamente.')
            return render(request, './perfil/profile_edit.html', {'user_profile': user_profile})
    
    context = {
        'user_profile': user_profile,
    }
    return render(request, './perfil/profile_edit.html', context)

# Cambiar contraseña
@login_required
def password_change(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            # Mantener la sesión vigente después de cambiar la contraseña
            update_session_auth_hash(request, user)
            messages.success(request, 'Contraseña actualizada correctamente.')
            return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Por favor corrige los errores del formulario.')
    else:
        form = CustomPasswordChangeForm(user=request.user)

    context = {
        'form': form,
        'user_profile': getattr(request.user, 'userprofile', None),
    }
    return render(request, './perfil/password_change.html', context)
