
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.decorators.http import require_POST

from .forms import StaffUserForm


def is_admin(user):
    return user.is_superuser or user.groups.filter(name='Admin').exists()


@login_required
@user_passes_test(is_admin)
def create_staff_user(request):

    if request.method == 'POST':
        form = StaffUserForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "New staff account created successfully!"
            )
            return redirect('staff_list')

    else:
        form = StaffUserForm()

    return render(request, 'accounts/create_staff.html', {
        'form': form
    })


@login_required
@user_passes_test(is_admin)
def staff_list(request):

    users = User.objects.filter(
        groups__name__in=['Doctor', 'Receptionist']
    ).distinct().order_by('-date_joined')

    return render(request, 'accounts/staff_list.html', {
        'users': users
    })


@login_required
@user_passes_test(is_admin)
@require_POST
def toggle_staff_status(request, user_id):

    staff = get_object_or_404(
        User,
        id=user_id,
        groups__name__in=['Doctor', 'Receptionist']
    )

    staff.is_active = not staff.is_active
    staff.save(update_fields=['is_active'])

    if staff.is_active:
        messages.success(request, "Staff account activated successfully!")
    else:
        messages.success(request, "Staff account deactivated successfully!")

    return redirect('staff_list')
@login_required
@user_passes_test(is_admin)
@require_POST
def delete_staff_user(request, user_id):
    staff = get_object_or_404(
        User,
        id=user_id,
        groups__name__in=['Doctor', 'Receptionist']
    )

    staff.delete()

    messages.success(
        request,
        "Staff account deleted successfully!"
    )

    return redirect('staff_list')