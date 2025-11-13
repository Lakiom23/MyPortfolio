from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile, Project

class UserRegistrationForm(UserCreationForm):
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-input',  # ← Cambiado
            'placeholder': 'Email'
        }),
        help_text="Ingrese un correo válido."
    )
    
    first_name = forms.CharField(
        max_length=30,
        required=True,
        help_text="Ingrese su nombre.",
        widget=forms.TextInput(attrs={
            'class': 'form-input',  # ← Cambiado
            'placeholder': 'Nombre'
        }),label = "Nombre"
    )
    
    last_name = forms.CharField(
        max_length=30,
        required=True,
        help_text="Ingrese su apellido.",
        widget=forms.TextInput(attrs={
            'class': 'form-input', 
            'placeholder': 'Apellido'
        })
        ,label = "Apellido"
    )
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-input',  
                'placeholder': 'Nombre de usuario',
            }),
            'password1': forms.PasswordInput(attrs={
                'class': 'form-input',  
                'placeholder': 'Contraseña'
            }),
            'password2': forms.PasswordInput(attrs={
                'class': 'form-input',  
                'placeholder': 'Confirmar Contraseña'
            }),
        }
        labels = {
            'username': 'Nombre de usuario',
            'password1': 'Contrasenia', 
            'password2': 'Confirmar Contrasenia',
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Personalizar mensajes de ayuda de contraseña
        self.fields['password1'].help_text = """
        Tu contraseña debe tener:
        • Mínimo 8 caracteres
        • No puede ser solo números
        • No puede ser demasiado común
        """
        self.fields['password2'].help_text = """
        • Ingrese la misma contraseña
        """
        self.fields['password1'].label = "Contrasenia"
        self.fields['password2'].label = "Confirmar Contrasenia"
        self.fields['password2'].help_text = """
        • Ingrese la misma contraseña
        """
        self.fields['username'].help_text = """
        Tu nombre puede tener maximo 150,digitos y @/./+/-/_   
        """
        
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("El correo ya está en uso. Por favor, elija otro.")
        return email
    
class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'description','project_type', 'link', 'repository', 'image', 'technologies', 'is_public', 'featured', 'start_date', 'end_date']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titulo del Proyecto'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Descripcion del Proyecto'}),
            'project_type': forms.Select(attrs={'class': 'form-control'}),
            'link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Link'}),
            'repository': forms.URLInput(attrs={'class': 'form-control', 'placeholder': ' Link del Repositorio'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control-file'}),
            'technologies': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Tecnologias usadas (separe por comas)'}),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'title': 'Titulo',
            'description': 'Descripcion',
            'project_type': 'Tipo de Proyecto',
            'link': 'Link',
            'repository': 'Repositorio',
            'image': 'Imagen',
            'technologies': 'Tecnologias',
            'is_public': '¿Es Publico?',
            'featured': '¿Destacado?',
            'start_date': 'Fecha de Inicio',
            'end_date': 'Fecha de Finalizacion',
        }
        
    def clean_title(self):
        
        title = self.cleaned_data.get('title')
        if not title or title.strip() == "":
            raise forms.ValidationError("El título no puede estar vacío.")
        return title.strip()

    def clean_technologies(self):
        technologies = self.cleaned_data.get('technologies')
        if technologies:
            tech_list = [tech.strip() for tech in technologies.split(',') if tech.strip()]
            return ', '.join(tech_list)
        return technologies

        if not tech_list:
            raise forms.ValidationError("Debe ingresar al menos una tecnología.")
            return ', '.join(tech_list)
        return technologies
    
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date and start_date > end_date:
            raise forms.ValidationError(["La fecha de inicio no puede ser posterior a la fecha de finalización."])
        
        return cleaned_data
    
    def __init__(self, *args, **kwargs ):
        super().__init__(*args, **kwargs)
        self.fields['image'].required = False
        self.fields['image'].widget.attrs.update({
            'class': 'form-control'})
        
class ContactForm(forms.Form):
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