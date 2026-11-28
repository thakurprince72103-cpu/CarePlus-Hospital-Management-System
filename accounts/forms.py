
from django import forms
from django.contrib.auth.models import User, Group
from django.contrib.auth.password_validation import validate_password


class StaffUserForm(forms.ModelForm):

    ROLE_CHOICES = [
        ('Doctor', 'Doctor'),
        ('Receptionist', 'Receptionist'),
    ]

    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        label="User Role"
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        label="Password",
        validators=[validate_password]
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)

        user.set_password(self.cleaned_data['password'])

        if commit:
            user.save()

            role = self.cleaned_data['role']
            group = Group.objects.get(name=role)
            user.groups.add(group)

        return user
