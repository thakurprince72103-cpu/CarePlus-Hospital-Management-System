
from django.contrib import admin
from .models import Bill


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'patient', 'appointment',
        'total_amount', 'payment_status', 'created_at'
    )
    search_fields = ('patient__name',)
    list_filter = ('payment_status', 'created_at')
