from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile
from socials.models import SocialNetwork
from skills.models import Skill
from projects.models import Project
# Admin Inline para UserProfile
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Perfil de Usuario'
    fields = ('specialty', 'title', 'bio', 'profile_image', 'phone', 'email_public', 'address', 'curriculum', 'is_portfolio_public')

# Extender el User Admin
class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_specialty', 'is_staff')
    list_filter = ('userprofile__specialty', 'is_staff', 'is_superuser')
    
    def get_specialty(self, obj):
        return obj.userprofile.specialty
    get_specialty.short_description = 'Especialidad'

# SocialNetwork Admin
class SocialNetworkAdmin(admin.ModelAdmin):
    list_display = ('user', 'platform', 'url', 'username', 'is_public', 'order')
    list_filter = ('platform', 'is_public', 'user')
    search_fields = ('user__username', 'platform', 'url')
    list_editable = ('order', 'is_public')

# Skill Admin
class SkillAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'description', 'order')
    list_filter = ('user',)
    search_fields = ('user__username', 'name')
    list_editable = ('order',)

# Project Admin
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'project_type', 'featured', 'is_public', 'created_at')
    list_filter = ('project_type', 'featured', 'is_public', 'user')
    search_fields = ('title', 'description', 'technologies', 'user__username')
    list_editable = ('featured', 'is_public')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Información Básica', {
            'fields': ('user', 'title', 'description', 'project_type')
        }),
        ('Enlaces e Imagen', {
            'fields': ('link', 'repository', 'image')
        }),
        ('Tecnologías y Fechas', {
            'fields': ('technologies', 'start_date', 'end_date')
        }),
        ('Configuración', {
            'fields': ('featured', 'is_public')
        }),
        ('Metadatos', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

# Reregistrar UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Registrar los modelos
admin.site.register(UserProfile)
admin.site.register(SocialNetwork, SocialNetworkAdmin)
admin.site.register(Skill, SkillAdmin)
admin.site.register(Project, ProjectAdmin)