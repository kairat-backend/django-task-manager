from django import forms
from django.contrib.auth.models import User

class RegisterForm(forms.ModelForm):
    password = forms.CharField(
    min_length=8,
    max_length=8,
    widget=forms.PasswordInput
    )

    class Meta:
        model = User
        fields = ['username']

    def clean_username(self):
        username = self.cleaned_data['username']

        if len(username) < 4:
            raise forms.ValidationError('Логин должен содержать минимум 4 символа.')

        return username

    def clean_password(self):
        password = self.cleaned_data['password']

        if not password.isdigit():
            raise forms.ValidationError('Пароль должен состоять только из цифр.')

        return password