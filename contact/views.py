from django.shortcuts import render, redirect, get_object_or_404
from .forms import ContactForm
from django.core.mail import EmailMessage
from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
import time

# Configuración (puedes mover a settings.py si prefieres)
CONTACT_RATE_LIMIT_SECONDS = 60  # segundos mínimo entre envíos desde misma IP

def _get_client_ip(request):
    # Si estás detrás de proxy, usa HTTP_X_FORWARDED_FOR según tu despliegue
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

# Create your views here.
#contacto
def contact(request):
    if request.method == 'POST':
        client_ip = _get_client_ip(request)
        cache_key = f"contact_rate_{client_ip}"
        last = cache.get(cache_key)
        if last and time.time() - last < CONTACT_RATE_LIMIT_SECONDS:
            messages.error(request, "Por favor espera antes de volver a enviar tu mensaje.")
            return redirect('contact:contact')

        form = ContactForm(request.POST)
        if form.is_valid():
            # Guardar la hora para rate-limiting
            cache.set(cache_key, time.time(), CONTACT_RATE_LIMIT_SECONDS)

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
                return redirect('contact:contact')

            email = EmailMessage(subject=subject, body=body, to=[to_email])
            # mejor usar Reply-To correctamente:
            email.extra_headers = {'Reply-To': data.get('email')}
            try:
                email.send(fail_silently=False)
                messages.success(request, "Gracias — tu mensaje fue enviado correctamente.")
                return redirect('contact:contact')
            except Exception:
                messages.error(request, "Error al enviar el mensaje. Intenta más tarde.")
    else:
        form = ContactForm()

    return render(request, 'contacto/contact.html', {'form': form})


