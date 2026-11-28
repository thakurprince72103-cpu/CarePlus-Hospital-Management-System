
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import login_required

from .forms import BillForm
from .models import Bill
from accounts.decorators import role_required


@login_required
@role_required('Receptionist')
def add_bill(request):

    if request.method == 'POST':
        form = BillForm(request.POST)

        if form.is_valid():
            bill = form.save(commit=False)

            bill.total_amount = (
                bill.consultation_fee
                + (bill.medicine_charges or Decimal('0.00'))
                + (bill.other_charges or Decimal('0.00'))
            )

            bill.save()
            return redirect('bill_list')

    else:
        form = BillForm()

    return render(request, 'billing/bill_form.html', {'form': form})


@login_required
@role_required('Receptionist')
def bill_list(request):

    query = request.GET.get('q', '')

    bills = Bill.objects.all().order_by('-id')

    if query:
        bills = bills.filter(
            Q(patient__name__icontains=query) |
            Q(payment_status__icontains=query) |
            Q(id__icontains=query)
        )

    return render(request, 'billing/bill_list.html', {
        'bills': bills,
        'query': query
    })


@login_required
@role_required('Receptionist')
def bill_detail(request, bill_id):

    bill = get_object_or_404(Bill, id=bill_id)

    return render(request, 'billing/bill_detail.html', {
        'bill': bill
    })


@login_required
@role_required('Receptionist')
def edit_bill(request, bill_id):

    bill = get_object_or_404(Bill, id=bill_id)

    if request.method == 'POST':
        form = BillForm(request.POST, instance=bill)

        if form.is_valid():
            updated_bill = form.save(commit=False)

            updated_bill.total_amount = (
                updated_bill.consultation_fee
                + (updated_bill.medicine_charges or Decimal('0.00'))
                + (updated_bill.other_charges or Decimal('0.00'))
            )

            updated_bill.save()
            return redirect('bill_list')

    else:
        form = BillForm(instance=bill)

    return render(request, 'billing/bill_edit.html', {
        'form': form,
        'bill': bill
    })


@login_required
@role_required('Receptionist')
def delete_bill(request, bill_id):

    bill = get_object_or_404(Bill, id=bill_id)

    if request.method == 'POST':
        bill.delete()
        return redirect('bill_list')

    return render(request, 'billing/bill_delete.html', {
        'bill': bill
    })


@login_required
@role_required('Receptionist')
def update_payment_status(request, bill_id):

    bill = get_object_or_404(Bill, id=bill_id)

    if request.method == 'POST':
        new_status = request.POST.get('payment_status')

        if new_status in ['Pending', 'Paid', 'Failed']:
            bill.payment_status = new_status
            bill.save(update_fields=['payment_status'])

    return redirect('bill_list')
