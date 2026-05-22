#  Author : Musa Syfullah Hamzah

from django import forms
from django.contrib.auth import get_user_model
from .models import Message

User = get_user_model()


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['recipient', 'subject', 'body']
        widgets = {
            'recipient': forms.Select(attrs={'class': 'form-control'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields['recipient'].queryset = User.objects.exclude(id=user.id)
            
            self.fields['recipient'].empty_label = "Select a recipient"

    def clean(self):
        cleaned_data = super().clean()
        action = self.data.get('action')

        if action == 'send':
            if not cleaned_data.get('recipient'):
                self.add_error('recipient', 'Recipient is required.')
            if not cleaned_data.get('body'):
                self.add_error('body', 'Message body is required.')

        return cleaned_data