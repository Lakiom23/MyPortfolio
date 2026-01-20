from django import forms
from .models import Project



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