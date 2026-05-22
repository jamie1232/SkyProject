#AUTHOR:Jack Connolly

from django.db import models
from django.db import connection
from django.contrib.auth.models import User
class Project(models.Model):
    projectID = models.AutoField(db_column='projectID', primary_key=True) #get fields from Project table
    teamID = models.IntegerField(db_column='teamID')
    projectName = models.TextField(db_column='projectName')
    jiraboardLink = models.TextField(db_column='jiraboardLink', null=True, blank=True)
    repoURL = models.TextField(db_column='repoURL', null=True, blank=True)
    class Meta:
            managed = False
            db_table = 'Projects'

class Skill(models.Model):
    skillID = models.AutoField(db_column='skillID', primary_key=True) #get fields from Skills table
    skillName = models.TextField(db_column='skillName')
    class Meta:
            managed = False
            db_table = 'Skills'

class Engineer(models.Model):
    engineerID = models.AutoField(db_column='engineerID', primary_key=True) #get fields from Engineer table
    teamID = models.IntegerField(db_column='teamID')
    userID = models.IntegerField(db_column='userID')
    skills = models.TextField(db_column='skills', null=True, blank=True)
    role = models.TextField(db_column='role', null=True, blank=True)
    class Meta:
            managed = False
            db_table = 'Engineer'

class Channel(models.Model):
    channelID = models.AutoField(db_column='channelID', primary_key=True) #get fields from Channel table
    teamID = models.IntegerField(db_column='teamID')
    channelType = models.TextField(db_column='channelType')
    channelName = models.TextField(db_column='channelName', null=True, blank=True)
    class Meta:
            managed = False
            db_table = 'Channels'

class Team_Dependency(models.Model):
    dependencyID = models.AutoField(db_column='dependencyID', primary_key=True) #get fields from Team Dependency table
    teamID = models.IntegerField(db_column='teamID')
    dependencyType = models.TextField(db_column='dependencyType')
    class Meta:
            managed = False
            db_table = 'Team_Dependency'
