from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_appointment, name='add_appointment'),
    path('list/', views.appointment_list, name='appointment_list'),
    path('<int:appointment_id>/', views.appointment_detail, name='appointment_detail'),
    path('<int:appointment_id>/edit/', views.edit_appointment, name='edit_appointment'),
    path('<int:appointment_id>/delete/', views.delete_appointment, name='delete_appointment'),
    path(
    '<int:appointment_id>/update-status/',
    views.update_appointment_status,
    name='update_appointment_status'
),
path('calendar/', views.appointment_calendar, name='appointment_calendar'),
] 