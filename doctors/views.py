
from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.contrib.auth.decorators import login_required

from .forms import DoctorForm
from .models import Doctor
from accounts.decorators import role_required


@login_required
@role_required()
def add_doctor(request):

    if request.method == 'POST':
        form = DoctorForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('add_doctor')

    else:
        form = DoctorForm()

    return render(request, 'doctors/doctor_form.html', {
        'form': form
    })


@login_required
@role_required('Receptionist', 'Doctor')
def doctor_list(request):

    search_query = request.GET.get('search', '')

    doctors = Doctor.objects.all().order_by('-id')

    if search_query:
        doctors = doctors.filter(
            models.Q(name__icontains=search_query) |
            models.Q(email__icontains=search_query) |
            models.Q(phone__icontains=search_query) |
            models.Q(specialization__icontains=search_query)
        )

    return render(request, 'doctors/doctor_list.html', {
        'doctors': doctors,
        'search_query': search_query,
    })


@login_required
@role_required('Receptionist', 'Doctor')
def doctor_detail(request, doctor_id):

    doctor = get_object_or_404(Doctor, id=doctor_id)

    return render(request, 'doctors/doctor_detail.html', {
        'doctor': doctor
    })


@login_required
@role_required()
def edit_doctor(request, doctor_id):

    doctor = get_object_or_404(Doctor, id=doctor_id)

    if request.method == 'POST':
        form = DoctorForm(request.POST, instance=doctor)

        if form.is_valid():
            form.save()
            return redirect('doctor_list')

    else:
        form = DoctorForm(instance=doctor)

    return render(request, 'doctors/doctor_edit.html', {
        'form': form,
        'doctor': doctor
    })


@login_required
@role_required()
def delete_doctor(request, doctor_id):

    doctor = get_object_or_404(Doctor, id=doctor_id)

    if request.method == 'POST':
        doctor.delete()
        return redirect('doctor_list')

    return render(request, 'doctors/doctor_delete.html', {
        'doctor': doctor
    })
