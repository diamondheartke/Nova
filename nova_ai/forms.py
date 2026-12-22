# nova_ai/forms.py

from django import forms

class ChatEntryForm(forms.Form):
    user_input = forms.CharField(
        max_length=10000,
        label="You",
        widget= forms.Textarea(attrs={"placeholder": "What do you wish to execute next?"})
    )