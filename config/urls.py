
from django.contrib import admin
from django.urls import path, include
from . import views
from django.contrib.auth import views as auth_views
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('reports/', views.reports, name='reports'),

    path('patients/', include('patients.urls')),
   path('doctors/', include('doctors.urls')),
   path('appointments/', include('appointments.urls')),
   path('billing/', include('billing.urls')),
   path(
    'reports/export-excel/',
    views.export_excel,
    name='export_excel'
),
path(
    'reports/export-pdf/',
    views.export_pdf,
    name='export_pdf'
),
path(
    'login/',
    views.RoleBasedLoginView.as_view(
    template_name='login.html',
    redirect_authenticated_user=True
),
    name='login'
),

path(
    'logout/',
    auth_views.LogoutView.as_view(),
    name='logout'
),
path('accounts/', include('accounts.urls')),
path(
    'doctor-dashboard/',
    views.doctor_dashboard,
    name='doctor_dashboard'
),
path('notifications/', include('notifications.urls')),
   
]
