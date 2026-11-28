
from django import forms
from .models import Bill


class AppointmentSelect(forms.Select):

    def create_option(
        self, name, value, label, selected,
        index, subindex=None, attrs=None
    ):
        option = super().create_option(
            name, value, label, selected,
            index, subindex=subindex, attrs=attrs
        )

        if value and hasattr(value, 'instance'):
            appointment = value.instance

            option['attrs']['data-patient-id'] = str(
                appointment.patient_id
            )

            option['attrs']['data-consultation-fee'] = str(
                appointment.doctor.consultation_fee
            )

        return option


class BillForm(forms.ModelForm):

    class Meta:
        model = Bill

        fields = [
            'patient',
            'appointment',
            'consultation_fee',
            'medicine_charges',
            'other_charges',
            'payment_status',
        ]

        widgets = {
            'appointment': AppointmentSelect(),

            'consultation_fee': forms.NumberInput(attrs={
                'placeholder': 'Enter consultation fee',
                'step': '0.01',
                'id': 'consultation_fee'
            }),

            'medicine_charges': forms.NumberInput(attrs={
                'placeholder': 'Enter medicine charges',
                'step': '0.01'
            }),

            'other_charges': forms.NumberInput(attrs={
                'placeholder': 'Enter other charges',
                'step': '0.01'
            }),

            'payment_status': forms.Select(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['appointment'].queryset = (
            self.fields['appointment'].queryset.select_related(
                'patient', 'doctor'
            )
        )

    def clean(self):
        cleaned_data = super().clean()

        patient = cleaned_data.get('patient')
        appointment = cleaned_data.get('appointment')

        if patient and appointment:

            if appointment.patient != patient:
                self.add_error(
                    'appointment',
                    'Selected appointment does not belong to this patient.'
                )

            existing_bill = Bill.objects.filter(
                appointment=appointment
            )

            if self.instance.pk:
                existing_bill = existing_bill.exclude(
                    pk=self.instance.pk
                )

            if existing_bill.exists():
                self.add_error(
                    'appointment',
                    'A bill already exists for this appointment.'
                )

        return cleaned_data
