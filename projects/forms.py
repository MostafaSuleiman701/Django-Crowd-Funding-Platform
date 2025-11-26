from django import forms
from .models import Project
from datetime import date 

class ProjectCreateForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'details', 'total_target', 'start_date', 'end_date']
        
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if not start_date or not end_date:
            return cleaned_data

        if end_date <= start_date:
            self.add_error('end_date', "End date must be strictly after the start date.")
        
        if start_date < date.today():
            self.add_error('start_date', "Start date cannot be in the past.")

        return cleaned_data