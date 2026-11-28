
from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.contrib.auth.decorators import login_required

from .forms import PatientForm
from .models import Patient
from accounts.decorators import role_required


@login_required
@role_required('Receptionist')
def add_patient(request):

    if request.method == 'POST':
        form = PatientForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('add_patient')

    else:
        form = PatientForm()

    return render(request, 'patients/patient_form.html', {
        'form': form
    })



@login_required
@role_required('Receptionist', 'Doctor')
def patient_list(request):

    search_query = request.GET.get('search', '')

    is_admin = (
        request.user.is_superuser or
        request.user.groups.filter(name='Admin').exists()
    )

    is_doctor = request.user.groups.filter(
        name='Doctor'
    ).exists()

    if is_doctor and not is_admin:
        patients = Patient.objects.filter(
            appointments__doctor__email__iexact=request.user.email
        ).distinct().order_by('-id')
    else:
        patients = Patient.objects.all().order_by('-id')

    if search_query:
        patients = patients.filter(
            models.Q(name__icontains=search_query) |
            models.Q(email__icontains=search_query) |
            models.Q(phone__icontains=search_query)
        )

    return render(request, 'patients/patient_list.html', {
        'patients': patients,
        'search_query': search_query,
    })


@login_required
@role_required('Receptionist', 'Doctor')
def patient_detail(request, patient_id):

    is_admin = (
        request.user.is_superuser or
        request.user.groups.filter(name='Admin').exists()
    )

    is_doctor = request.user.groups.filter(
        name='Doctor'
    ).exists()

    if is_doctor and not is_admin:
        patient = get_object_or_404(
            Patient,
            id=patient_id,
            appointments__doctor__email__iexact=request.user.email
        )
    else:
        patient = get_object_or_404(
            Patient,
            id=patient_id
        )

    return render(request, 'patients/patient_detail.html', {
        'patient': patient
    })

@login_required
@role_required('Receptionist')
def edit_patient(request, patient_id):

    patient = get_object_or_404(
        Patient,
        id=patient_id
    )

    if request.method == 'POST':
        form = PatientForm(
            request.POST,
            instance=patient
        )

        if form.is_valid():
            form.save()
            return redirect('patient_list')

    else:
        form = PatientForm(instance=patient)

    return render(request, 'patients/patient_edit.html', {
        'form': form,
        'patient': patient
    })




@login_required
@role_required('Receptionist')
def delete_patient(request, patient_id):

    patient = get_object_or_404(Patient, id=patient_id)

    if request.method == 'POST':
        patient.delete()
        return redirect('patient_list')

    return render(request, 'patients/patient_delete.html', {
        'patient': patient
    })
