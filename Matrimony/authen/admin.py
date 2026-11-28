from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, ProImage

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Profile details', {'fields': ('phone_number', 'date_of_birth', 'gender', 'age')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Profile details', {'fields': ('phone_number', 'date_of_birth', 'gender', 'age')}),
    )


@admin.register(ProImage)
class ProImageAdmin(admin.ModelAdmin):
    list_display = ('user', 'Proimage')
