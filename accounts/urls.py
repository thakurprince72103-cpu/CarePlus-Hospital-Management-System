
from django.urls import path
from . import views

urlpatterns = [
    path('create-staff/', views.create_staff_user, name='create_staff'),
    path('staff-list/', views.staff_list, name='staff_list'),

    path(
        'toggle-status/<int:user_id>/',
        views.toggle_staff_status,
        name='toggle_staff_status'
    ),
    path(
    'delete-staff/<int:user_id>/',
    views.delete_staff_user,
    name='delete_staff_user'
),
]
