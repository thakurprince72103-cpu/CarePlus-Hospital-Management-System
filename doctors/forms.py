
from django import forms
from .models import Doctor


class DoctorForm(forms.ModelForm):

    class Meta:
        model = Doctor

        fields = [
            'name',
            'email',
            'phone',
            'specialization',
            'qualification',
            'experience',
            'consultation_fee',
            'available',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter doctor name'
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email address'
            }),

            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter phone number'
            }),

            'qualification': forms.TextInput(attrs={
                'placeholder': 'Enter qualification'
            }),

            'experience': forms.NumberInput(attrs={
                'placeholder': 'Years of experience'
            }),

            'consultation_fee': forms.NumberInput(attrs={
                'placeholder': 'Enter consultation fee'
            }),
        }
