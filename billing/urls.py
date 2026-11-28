from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_bill, name='add_bill'),
    path('list/', views.bill_list, name='bill_list'),
    path('<int:bill_id>/', views.bill_detail, name='bill_detail'),
    path('<int:bill_id>/edit/', views.edit_bill, name='edit_bill'),
    path('<int:bill_id>/delete/', views.delete_bill, name='delete_bill'),
    path(
    '<int:bill_id>/update-payment/',
    views.update_payment_status,
    name='update_payment_status'
),
]