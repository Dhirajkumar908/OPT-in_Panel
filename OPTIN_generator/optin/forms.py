from django import forms
from django.forms import DateInput, NumberInput, DateTimeInput

from .models import *

class OptINforms(forms.ModelForm):
    # data = forms.DateField(widget=forms.SelectDateWidget)
    class Meta:
        model=OptIN
        fields=["name","email","number","data","HeaderFooter"]


#dnd_file upload form    
class file_upload(forms.Form):
    output_format_choise=[
        ('csv', ' CSV format'),
        ('txt', 'Txt formate')
    ]
    output_format=forms.ChoiceField(choices=output_format_choise, widget=forms.RadioSelect, label="Select output format")
    file=forms.FileField(widget=forms.FileInput(attrs={'class': 'form-control'}),label="Upload File", )


       
