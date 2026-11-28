from django import forms
from .models import Appointment

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = [
            'patient',
            'doctor',
            'appointment_date',
            'appointment_time',
            'reason',
            'status',
        ]

        widgets = {
            'appointment_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'appointment_time': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'reason': forms.Textarea(
                attrs={
                    'placeholder': 'Enter appointment reason',
                    'rows': 3
                }
            ),
        }