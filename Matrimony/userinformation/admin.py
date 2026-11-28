from django.contrib import admin
from .models import MatrimonialProfile


@admin.register(MatrimonialProfile)
class MatrimonialProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'religion', 'marital_status', 'city', 'is_active', 'updated_at')
    list_filter = ('is_active', 'religion', 'marital_status', 'state')
    search_fields = ('user__username', 'user__email', 'city', 'state')
    readonly_fields = ('created_at', 'updated_at')
