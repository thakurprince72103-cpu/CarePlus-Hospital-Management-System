
from django.db import models
from django.utils import timezone

from patients.models import Patient
from appointments.models import Appointment


class Bill(models.Model):

    PAYMENT_STATUS = [
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Failed', 'Failed'),
    ]

    invoice_number = models.CharField(
        max_length=30,
        unique=True,
        null=True,
        blank=True
    )

    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT,
        related_name='bills'
    )

    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.PROTECT,
        related_name='bills'
    )

    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    medicine_charges = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    other_charges = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='Pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):

        if not self.invoice_number:

            year = timezone.now().year
            prefix = f"INV-{year}-"

            last_bill = Bill.objects.filter(
                invoice_number__startswith=prefix
            ).order_by('-invoice_number').first()

            if last_bill:
                last_number = int(
                    last_bill.invoice_number.split('-')[-1]
                )
                new_number = last_number + 1
            else:
                new_number = 1

            self.invoice_number = f"{prefix}{new_number:04d}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.invoice_number} - {self.patient.name}"
    