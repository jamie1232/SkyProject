#AUTHOR: Jack Connolly
from django.db import models

class Audit(models.Model):
    auditID = models.AutoField(db_column='auditID', primary_key=True) #get fields from Audit table
    entityType = models.TextField(db_column='entityType')
    entityID = models.TextField(db_column='entityID', null=True, blank=True)
    actionID = models.TextField(db_column='actionID', null=True, blank=True)
    lastEditDate = models.DateTimeField(db_column='lastEditDate', auto_now_add=True)
    changedBy = models.TextField(db_column='changedBy')
    class Meta:
            db_table = 'Audit'
