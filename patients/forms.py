
from django import forms
from .models import Patient


class PatientForm(forms.ModelForm):

    class Meta:
        model = Patient

        fields = [
            'name',
            'email',
            'phone',
            'age',
            'gender',
            'address',
            'medical_history',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter patient name'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email address'
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter phone number',
                'maxlength': '10',
                'minlength': '10',
                'pattern': '[0-9]{10}',
                'title': 'Enter exactly 10 digits'
            }),
            'age': forms.NumberInput(attrs={
                'placeholder': 'Enter age'
            }),
            'address': forms.Textarea(attrs={
                'placeholder': 'Enter full address',
                'rows': 3
            }),
            'medical_history': forms.Textarea(attrs={
                'placeholder': 'Enter medical history',
                'rows': 3
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')

        if not phone or not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError(
                "Phone number must contain exactly 10 digits."
            )

        return phone
