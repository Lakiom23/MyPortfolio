from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Skill
from django.core.paginator import Paginator
# Create your views here.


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
                return redirect('skills:skill_list')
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
                return redirect('skills:skill_list')
    
    # Siempre retornar el template (tanto para GET como POST con errores)
    context = {
        'skill': skill,
        'action': 'Editar',
    }
    # calcular next_order por compatibilidad con el formulario
    last_skill = Skill.objects.filter(user=request.user).order_by('-order').first()
    next_order = (last_skill.order + 1) if last_skill else 0
    context['next_order'] = next_order
    return render(request, './habilidades/skill_form.html', context)
    
#elimnar habilidad    
@login_required   
def skill_delete(request,skill_id):
    skill = get_object_or_404(Skill, id=skill_id, user=request.user)
    if request.method == 'POST':
        skill_name = skill.name
        skill.delete()
        messages.success(request, f'Habilidad "{skill_name}" eliminada correctamente.')
        return redirect('skills:skill_list')
        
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

            return redirect('skills:skill_list')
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
