
from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_doctor, name='add_doctor'),
    path('list/', views.doctor_list, name='doctor_list'),
    path('<int:doctor_id>/', views.doctor_detail, name='doctor_detail'),
    path('<int:doctor_id>/edit/', views.edit_doctor, name='edit_doctor'),
    path('<int:doctor_id>/delete/', views.delete_doctor, name='delete_doctor'),
]
