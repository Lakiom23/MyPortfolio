from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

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
    

        
