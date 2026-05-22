from django.db import models
from django.db import connection


class Department(models.Model):
    department_id = models.AutoField(db_column='departmentID', primary_key=True)
    department_name = models.CharField(db_column='departmentName', max_length=255)
    department_head_id = models.TextField(db_column='departmentHead', null=True, blank=True)
    department_description = models.TextField(db_column='departmentDescription', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'Department'

    def __str__(self):
        return self.department_name

    def get_head_name(self):        #Return the full name of the department head, or None if not assigned.
        if not self.department_head_id:
            return None
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT firstName || ' ' || lastName
                FROM User
                WHERE userID = %s
            """, [self.department_head_id])
            row = cursor.fetchone()
            return row[0] if row else None

    def get_teams(self):                #Return a list of active team names in this department.
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT teamName FROM Teams
                WHERE departmentID = %s AND teamStatus = 'Active'
                ORDER BY teamName
            """, [self.department_id])
            return [row[0] for row in cursor.fetchall()]

    def get_team_count(self):                 #Return how many active teams are in this department.
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) FROM Teams
                WHERE departmentID = %s AND teamStatus = 'Active'
            """, [self.department_id])
            return cursor.fetchone()[0]
