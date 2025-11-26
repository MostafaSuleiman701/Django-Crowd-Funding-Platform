from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User  
import re

EGYPTIAN_MOBILE_PATTERN = r'^01[0125]\d{8}$'


class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    mobile_phone = forms.CharField(max_length=15)
    
    confirm_password = forms.CharField(label='Confirm password', widget=forms.PasswordInput)

    class Meta:
        model = User 
        fields = ('email', 'first_name', 'last_name', 'mobile_phone')

    def clean_mobile_phone(self):
        mobile = self.cleaned_data.get('mobile_phone')
        
        if not mobile:
            raise forms.ValidationError("Mobile phone is required.")

        if not re.match(EGYPTIAN_MOBILE_PATTERN, mobile):
            raise forms.ValidationError(
                "The mobile phone number must be valid Egyptian (11 digits and starting with 010, 011, 012 or 015)."
            )
        
        if User.objects.filter(mobile_phone=mobile).exists():
            raise forms.ValidationError("This mobile number is already in use.")
            
        return mobile

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password2") 
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
      
        return cleaned_data

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User 
        fields = ('email', 'first_name', 'last_name', 'mobile_phone', 'is_active', 'is_staff')