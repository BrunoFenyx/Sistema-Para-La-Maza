from django import forms

from .models import NewUser


class UserForm(forms.ModelForm):
    password = forms.CharField(
        label='Contraseña',
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
        }),
    )

    class Meta:
        model = NewUser
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'birth_date',
            'document',
            'area',
            'is_active',
            'is_superuser',
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'document': forms.TextInput(attrs={'class': 'form-control'}),
            'area': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_superuser': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, crear=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password'].required = crear
        if crear:
            self.fields['password'].help_text = 'Contraseña inicial del usuario.'
        else:
            self.fields['password'].help_text = 'Dejar en blanco para mantener la contraseña actual.'
