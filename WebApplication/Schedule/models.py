# AUTHOR:Jamie Buttigieg
from django.db import models

# Model representing a team in the system
class Team(models.Model):
    # Auto-incrementing primary key for the team
    team_id = models.AutoField(primary_key=True, db_column='teamID')
    # Name of the team
    team_name = models.CharField(max_length=255, db_column='teamName')

    class Meta:
        # Database table name
        db_table = 'Teams'
        # Managed by Django migrations
        managed = False

    def __str__(self):
        return self.team_name

# Model representing a meeting scheduled for a team
class Meeting(models.Model):
    # Choices for the platform used for the meeting
    PLATFORM_CHOICES = [
        ('microsoft_teams', 'Microsoft Teams'),
        ('zoom', 'Zoom'),
        ('google_meet', 'Google Meet'),
    ]

    # Choices for recurrence pattern of the meeting
    RECURRENCE_CHOICES = [
        ('none', 'Does not repeat'),
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    # Choices for when the recurrence ends
    END_CONDITION_CHOICES = [
        ('never', 'Never'),
        ('occurrences', 'After number of occurrences'),
        ('end_date', 'On a specific date'),
    ]

    # Foreign key to the Team model
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        db_column='team_id'
    )
    # Platform for the meeting
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    
    # Date of the meeting
    date = models.DateField()
    
    # Time of the meeting
    time = models.TimeField()
    
    # Message or description for the meeting
    message = models.TextField()
    
    # Recurrence pattern
    recurrence = models.CharField(max_length=20, choices=RECURRENCE_CHOICES, default='none')
    
    # Condition for when recurrence ends
    end_condition = models.CharField(max_length=20, choices=END_CONDITION_CHOICES, default='never')
    
    # Number of occurrences if end_condition is 'occurrences'
    occurrences = models.PositiveIntegerField(null=True, blank=True)
    
    # End date if end_condition is 'end_date'
    recurrence_end_date = models.DateField(null=True, blank=True)
    
    # Timestamp when the meeting was created
    created_at = models.DateTimeField(auto_now_add=True)
    

    def __str__(self):
        return f"{self.team} - {self.date} {self.time}"