from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Project
from .forms import ProjectForm
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.db.models import Q 

# Create your views here.
def project_list(request):
    page = request.GET.get('page', 1)
    results_per_page = 6

    # Parámetros de búsqueda / filtro
    query = request.GET.get('q', '').strip()
    technology_filter = request.GET.get('technology', '').strip()
    project_type_filter = request.GET.get('project_type', '').strip()

    # Base: proyectos del usuario
    projects = Project.objects.filter(user=request.user)

    # Aplicar búsqueda libre
    if query:
        projects = projects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(technologies__icontains=query)
        )

    # Filtros opcionales
    if technology_filter:
        projects = projects.filter(technologies__icontains=technology_filter)
    if project_type_filter:
        projects = projects.filter(project_type=project_type_filter)

    # Orden: siempre mostrar primero los destacados, luego por fecha
    projects = projects.order_by('-featured', '-created_at')

    # Obtener tecnologías únicas (para el select de filtro)
    all_technologies = Project.objects.filter(user=request.user).values_list('technologies', flat=True)
    unique_technologies = set()
    for tech_string in all_technologies:
        if tech_string:
            unique_technologies.update([t.strip() for t in tech_string.split(',') if t.strip()])

    # Paginación
    paginator = Paginator(projects, results_per_page)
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
        'project_type_choices': getattr(Project, 'PROJECT_TYPE_CHOICES', []),
    }
    return render(request, './proyectos/project_list.html', context)

#crear un nuevo proyecto
@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save(commit=False)
            project.user = request.user
            project.save()
            messages.success(request, 'Proyecto creado correctamente.')
            return redirect('projects:project_list')
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario.')
            return render(request, './proyectos/project_form.html', {'form': form})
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
            return redirect('projects:project_list')
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario.')
            return render(request, './proyectos/project_form.html', {'form': form})
        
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
        return redirect('projects:project_list')
    
    context = {
        'project': project,
    }
    return render(request , './proyectos/project_confirm_delete.html',context)

#Detalles del proyecto
# Detalles del proyecto (vista pública)
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    context = {
        'project': project,
    }
    return render(request, './proyectos/project_detail.html', context)

