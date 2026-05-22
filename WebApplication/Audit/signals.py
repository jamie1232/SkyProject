#AUTHOR: Jack Connolly
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Audit
from Admin.models import Project, Skill, Engineer, Channel, Team_Dependency
from Schedule.models import Meeting
from Message.models import Message
from Teams.models import Team
from Organisation.models import Department
models = [Project, Department, Skill, Engineer, Channel, Team_Dependency, Message, Meeting, Team] #models we want to check on changes for

def create_audit_log(instance, action): #function to create an audit log
    Audit.objects.create(
        entityType=instance.__class__.__name__, #get the table name for whatever model was updated
        entityID=str(instance.pk), 
        actionID=action)

for model in models:
    @receiver(post_save, sender=model) 
    def audit_save_handler(sender, instance, created, **kwargs):
        action = 'INSERT' if created else 'UPDATE'
        create_audit_log(instance, action) #check for insert or update actions

    @receiver(post_delete, sender=model)
    def audit_delete_handler(sender, instance, **kwargs):
        create_audit_log(instance, 'DELETE') #check for delete actions