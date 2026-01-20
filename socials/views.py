from django.shortcuts import render ,redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import SocialNetwork
import logging

logger = logging.getLogger(__name__)

# Create your views here.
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
                return redirect('socials:social_list')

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
                return redirect('socials:social_list')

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
        return redirect('socials:social_list')

    return render(request, './redessociales/social_confirm_delete.html', {'social': social})
