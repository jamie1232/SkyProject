# AUTHOR:Jamie Buttigieg
from datetime import datetime

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Meeting,Team


class MeetingForm(forms.ModelForm):
    # Custom field for selecting a team
    team = forms.ModelChoiceField(
            queryset=Team.objects.all(), # Set the queryset to all Team objects to populate the dropdown
            widget=forms.Select(attrs={'class': 'form-input'}), # Use a select widget with a CSS class for styling
            label="Team",
            empty_label="Select a Team")
    class Meta:
        # Specify the model and fields for the form
        model = Meeting
        fields = [
            'team',
            'platform',
            'date',
            'time',
            'message',
            'recurrence',
            'end_condition',
            'occurrences',
            'recurrence_end_date',
        ]
        widgets = {
            # Widgets for form fields with custom attributes
            'team': forms.Select(attrs={'class': 'form-input'}), 
            'platform': forms.Select(attrs={'class': 'form-input'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-input'}),
            'message': forms.Textarea(attrs={'rows': 4, 'maxlength': 500, 'class': 'form-input'}),
            'recurrence': forms.Select(attrs={'class': 'form-input'}),
            'end_condition': forms.Select(attrs={'class': 'form-input'}),
            'occurrences': forms.NumberInput(attrs={'class': 'form-input', 'min': 1, 'placeholder': 'e.g. 5'}),
            'recurrence_end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
        }

    def clean_message(self):
        # Validate the message field length
        message = self.cleaned_data.get('message', '')
        if len(message) > 500:
            raise ValidationError("Message exceeds maximum length of 500 characters.")
        return message

    def clean(self):
        # Overall form validation
        cleaned_data = super().clean()

        team = cleaned_data.get('team') 
        date = cleaned_data.get('date')
        time = cleaned_data.get('time')
        recurrence = cleaned_data.get('recurrence')
        end_condition = cleaned_data.get('end_condition')
        occurrences = cleaned_data.get('occurrences')
        recurrence_end_date = cleaned_data.get('recurrence_end_date') 

        # Check if team is selected
        if not team:
            self.add_error('team', 'Please select a team.')

        # Check if date is provided
        if not date:
            self.add_error('date', 'Date is required.')

        # Check if meeting is in the future
        if date and time:
            meeting_datetime = datetime.combine(date, time)
            meeting_datetime = timezone.make_aware(
                meeting_datetime,
                timezone.get_current_timezone()
            )
            # Validate that the meeting date and time is in the future
            if meeting_datetime < timezone.now():
                raise ValidationError("Please select a future date and time.")

        # Validate recurrence settings
        if recurrence in ['daily', 'weekly', 'monthly']:
            if end_condition == 'occurrences':
                if not occurrences or occurrences < 1:
                    self.add_error('occurrences', 'Number of occurrences must be at least 1.')
            elif end_condition == 'end_date':
                if not recurrence_end_date:
                    self.add_error('recurrence_end_date', 'Please select an end date.')
                elif date and recurrence_end_date < date:
                    self.add_error('recurrence_end_date', 'End date must be after start date.')

        return cleaned_data