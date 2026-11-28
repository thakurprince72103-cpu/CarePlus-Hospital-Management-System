
from django.contrib import admin
from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'name', 'specialization',
        'qualification', 'experience',
        'consultation_fee', 'available'
    )
    search_fields = ('name', 'email', 'specialization')
    list_filter = ('specialization', 'available')
