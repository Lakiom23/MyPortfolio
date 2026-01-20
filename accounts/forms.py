from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from django.utils.translation import gettext_lazy as _

class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label=_("Contraseña actual"),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input w-full rounded-lg border-border-subtle bg-background-light/50 px-4 py-2.5 text-text-main text-sm dark:text-white dark:placeholder-white/60 dark:bg-gray-900',
            'placeholder': 'Contraseña actual',
            'autocomplete': 'current-password'
        })
    )

    new_password1 = forms.CharField(
        label=_("Nueva contraseña"),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input w-full rounded-lg border-border-subtle bg-background-light/50 px-4 py-2.5 text-text-main text-sm dark:text-white dark:placeholder-white/60 dark:bg-gray-900',
            'placeholder': 'Nueva contraseña',
            'autocomplete': 'new-password'
        }),
        help_text=None
    )

    new_password2 = forms.CharField(
        label=_("Confirmar nueva contraseña"),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input w-full rounded-lg border-border-subtle bg-background-light/50 px-4 py-2.5 text-text-main text-sm dark:text-white dark:placeholder-white/60 dark:bg-gray-900',
            'placeholder': 'Repetir nueva contraseña',
            'autocomplete': 'new-password'
        })
    )