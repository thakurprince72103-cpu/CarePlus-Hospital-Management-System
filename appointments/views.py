
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied

from .forms import AppointmentForm
from .models import Appointment
from accounts.decorators import role_required
from notifications.utils import (
    send_notification,
    notify_group,
    notify_admins
)


@login_required
@role_required('Receptionist')
def add_appointment(request):

    if request.method == 'POST':
        form = AppointmentForm(request.POST)

        if form.is_valid():
            appointment = form.save()

            message = (
                f"New appointment booked for "
                f"{appointment.patient.name} with "
                f"Dr. {appointment.doctor.name}."
            )

            link = f"/appointments/{appointment.id}/"

            notify_admins(
                "New Appointment",
                message,
                link
            )

            doctor_users = User.objects.filter(
                email__iexact=appointment.doctor.email,
                is_active=True
            )

            for doctor_user in doctor_users:
                send_notification(
                    doctor_user,
                    "New Appointment Assigned",
                    message,
                    link
                )

            return redirect('add_appointment')

    else:
        form = AppointmentForm()

    return render(request, 'appointments/appointment_form.html', {
        'form': form
    })


@login_required
@role_required('Receptionist', 'Doctor')
def appointment_list(request):

    query = request.GET.get('q', '')

    is_admin = (
        request.user.is_superuser or
        request.user.groups.filter(name='Admin').exists()
    )

    is_doctor = request.user.groups.filter(
        name='Doctor'
    ).exists()

    if is_doctor and not is_admin:
        appointments = Appointment.objects.filter(
            doctor__email__iexact=request.user.email
        ).order_by('-id')
    else:
        appointments = Appointment.objects.all().order_by('-id')

    if query:
        appointments = appointments.filter(
            Q(patient__name__icontains=query) |
            Q(doctor__name__icontains=query) |
            Q(status__icontains=query) |
            Q(reason__icontains=query)
        )

    return render(request, 'appointments/appointment_list.html', {
        'appointments': appointments,
        'query': query
    })


@login_required
@role_required('Receptionist', 'Doctor')
def appointment_detail(request, appointment_id):

    is_admin = (
        request.user.is_superuser or
        request.user.groups.filter(name='Admin').exists()
    )

    is_doctor = request.user.groups.filter(
        name='Doctor'
    ).exists()

    if is_doctor and not is_admin:
        appointment = get_object_or_404(
            Appointment,
            id=appointment_id,
            doctor__email__iexact=request.user.email
        )
    else:
        appointment = get_object_or_404(
            Appointment,
            id=appointment_id
        )

    return render(
        request,
        'appointments/appointment_detail.html',
        {'appointment': appointment,
        'is_doctor': request.user.groups.filter(name='Doctor').exists(),
    })


@login_required
@role_required('Receptionist')
def edit_appointment(request, appointment_id):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    if request.method == 'POST':
        form = AppointmentForm(
            request.POST,
            instance=appointment
        )

        if form.is_valid():
            form.save()
            return redirect('appointment_list')

    else:
        form = AppointmentForm(instance=appointment)

    return render(request, 'appointments/appointment_edit.html', {
        'form': form,
        'appointment': appointment
    })


@login_required
@role_required('Receptionist')
def delete_appointment(request, appointment_id):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    if request.method == 'POST':
        appointment.delete()
        return redirect('appointment_list')

    return render(request, 'appointments/appointment_delete.html', {
        'appointment': appointment
    })


@login_required
@role_required('Receptionist', 'Doctor')
@require_POST
def update_appointment_status(request, appointment_id):

    is_admin = (
        request.user.is_superuser or
        request.user.groups.filter(name='Admin').exists()
    )

    is_doctor = request.user.groups.filter(
        name='Doctor'
    ).exists()

    if is_doctor and not is_admin:

        appointment = get_object_or_404(
            Appointment,
            id=appointment_id,
            doctor__email__iexact=request.user.email
        )

        new_status = request.POST.get('status')

        if new_status == 'Confirmed':
            if appointment.status != 'Pending':
                raise PermissionDenied

        elif new_status == 'Completed':
            if appointment.status != 'Confirmed':
                raise PermissionDenied

        else:
            raise PermissionDenied

    else:

        appointment = get_object_or_404(
            Appointment,
            id=appointment_id
        )

        new_status = request.POST.get('status')

        valid_statuses = [
            'Pending',
            'Confirmed',
            'Completed',
            'Cancelled'
        ]

        if new_status not in valid_statuses:
            raise PermissionDenied

    old_status = appointment.status

    appointment.status = new_status
    appointment.save(update_fields=['status'])

    message = (
        f"Appointment of {appointment.patient.name} "
        f"with Dr. {appointment.doctor.name} "
        f"has been updated from {old_status} to {new_status}."
    )

    link = f"/appointments/{appointment.id}/"

    if is_doctor and not is_admin:

        notify_admins(
            "Appointment Status Updated",
            message,
            link
        )

        notify_group(
            "Receptionist",
            "Appointment Status Updated",
            message,
            link
        )

    else:

        doctor_users = User.objects.filter(
            email__iexact=appointment.doctor.email,
            is_active=True
        )

        for doctor_user in doctor_users:
            send_notification(
                doctor_user,
                "Appointment Status Updated",
                message,
                link
            )

    if is_doctor and not is_admin:
        return redirect('doctor_dashboard')

    return redirect('appointment_list')


@login_required
@role_required('Receptionist', 'Doctor')
def appointment_calendar(request):

    is_admin = (
        request.user.is_superuser or
        request.user.groups.filter(name='Admin').exists()
    )

    is_doctor = request.user.groups.filter(name='Doctor').exists()

    if is_doctor and not is_admin:
        appointments = Appointment.objects.filter(
            doctor__email__iexact=request.user.email
        )
    else:
        appointments = Appointment.objects.all()

    calendar_events = []

    for appointment in appointments:
        calendar_events.append({
            'color': {
                'Pending': '#f59e0b',
                'Confirmed': '#2878b5',
                'Completed': '#16a34a',
                'Cancelled': '#dc2626',
            }.get(appointment.status, '#64748b'),

            'id': appointment.id,

            'title': (
                f"{appointment.patient.name} - "
                f"Dr. {appointment.doctor.name}"
            ),

            'start': (
                appointment.appointment_date.isoformat()
                + 'T'
                + appointment.appointment_time.strftime('%H:%M:%S')
            ),

            'status': appointment.status,
            'url': f"/appointments/{appointment.id}/",
        })

    return render(request, 'appointments/appointment_calendar.html', {
        'calendar_events': calendar_events
    })
