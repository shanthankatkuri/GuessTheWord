from django import forms 
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
import re

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'password1', 'password2')
        help_texts = {
            "username": None,
            "password1": None,
            "password2": None,
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove help text from password fields
        self.fields['password1'].help_text = None
        self.fields['password2'].help_text = None
        self.fields['username'].help_text = None
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if len(username) < 5:
            raise forms.ValidationError("Username must be at least 5 characters long.")
        if not re.search(r"[A-Z]", username):
            raise forms.ValidationError("Username must contain at least one uppercase letter.")
        if not re.search(r"[a-z]", username):
            raise forms.ValidationError("Username must contain at least one lowercase letter.")
        return username
    
    def clean_password1(self):
        password = self.cleaned_data.get("password1")
        if len(password) < 5:
            raise forms.ValidationError("Password must be at least 5 characters long.")
        if not re.search(r"[A-Za-z]", password):
            raise forms.ValidationError("Password must contain at least one letter.")
        if not re.search(r"[0-9]", password):
            raise forms.ValidationError("Password must contain at least one number.")
        if not re.search(r"[$%*@]", password):
            raise forms.ValidationError("Password must contain at least one special character ($, %, *, @).")
        return password

