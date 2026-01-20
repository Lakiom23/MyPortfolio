from django import forms

class ContactForm(forms.Form):
    hp = forms.CharField(required=False, widget=forms.HiddenInput)
    name = forms.CharField(max_length=120, required=True, widget=forms.TextInput(attrs={
        'class': 'form-input', 'placeholder': 'Tu nombre'
    }))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-input', 'placeholder': 'Tu correo'
    }))
    subject = forms.CharField(max_length=200, required=False, widget=forms.TextInput(attrs={
        'class': 'form-input', 'placeholder': 'Asunto (opcional)'
    }))
    phone = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={
        'class': 'form-input', 'placeholder': 'Teléfono (opcional)'
    }))
    message = forms.CharField(required=True, widget=forms.Textarea(attrs={
        'class': 'form-input', 'placeholder': 'Escribe tu mensaje aquí minimo de 10 caractateres...', 'rows':6
    }))

    def clean_message(self):
        msg = self.cleaned_data.get('message', '').strip()
        if len(msg) < 10:
            raise forms.ValidationError("El mensaje es muy corto.")
        return msg
    
    def clean_hp(self):
        hp = self.cleaned_data.get('hp', '')
        if hp:
            raise forms.ValidationError("Campo anti-spam debe estar vacío.")
        return hp