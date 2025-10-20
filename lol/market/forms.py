from django import forms
from .models import Number
import csv
import io

class NumberUploadForm(forms.Form):
    csv_file = forms.FileField(
        label='Select CSV file',
        help_text='Must be a CSV file with columns: value,price'
    )
    
    def clean_csv_file(self):
        csv_file = self.cleaned_data['csv_file']
        if not csv_file.name.endswith('.csv'):
            raise forms.ValidationError('File must be a CSV')
        return csv_file

class SingleNumberForm(forms.ModelForm):
    class Meta:
        model = Number
        fields = ['value', 'price']
        widgets = {
            'value': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 rounded-lg bg-white/10 border border-white/20 text-white',
                'placeholder': '07012345678'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 rounded-lg bg-white/10 border border-white/20 text-white',
                'placeholder': '500.00'
            })
        }