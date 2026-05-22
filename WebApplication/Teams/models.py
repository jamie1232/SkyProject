#AUTHOR:Jack Connolly

from django.db import models
from django.db import connection
class Team(models.Model):
    teamID = models.AutoField(db_column="teamID", primary_key=True) # get teamID from the teams table, set it as primary key and ensure it auto increments
    teamName = models.TextField(db_column="teamName") # get teamName
    contact = models.TextField(db_column="contactEmail", null=True, blank=True) # get contact email
    status = models.TextField(db_column="teamStatus", default="Active") # get team status
    managerID = models.IntegerField(db_column="managerID") # get managerID
    departmentID = models.IntegerField(db_column="departmentID") # get departmentID
    teamDescription = models.TextField(db_column="teamDescription", null=True, blank=True) # get team description
    class Meta:
        managed = False #ensures django does not change the database table
        db_table = "Teams" #points django to the table Teams in the database

    def get_manager(self): #function to get the manager name
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT u.firstName || " " || u.lastName 
                FROM User u
                JOIN Teams t on u.userID = t.managerID
                WHERE t.teamID = %s""", [self.teamID]) #SQL to get the managers first name and last name and combine them, where the teamID matches the current team
            row = cursor.fetchone() #Get the first row of the result
            return row[0] if row else "No manager assigned" #Check if a manager was found, if so return the name, if not return "No manager assigned"

    def get_skills(self): #Same explanation as get_manager but for skills instead
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT DISTINCT s.skillName 
                FROM Skills s
                JOIN Skill_Allocation sa ON s.skillID = sa.skillID
                JOIN Engineer e ON sa.engineerID = e.engineerID
                WHERE e.teamID = %s""", [self.teamID]) #Getting all skills allocated to engineers in the team, ensures unique using DISTINCT
            rows = cursor.fetchall()
            return ", ".join([row[0] for row in rows]) if rows else "No skills listed"

    def get_dependencies(self): #same as above functions but for dependencies
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT DISTINCT td.dependencyType || " from " || t.teamName
                FROM Team_Dependency td
                JOIN Teams t ON td.teamID = t.teamID
                WHERE td.teamID = %s""", [self.teamID])
            allDependencies = [row[0] for row in cursor.fetchall()]
            return ", ".join(allDependencies) if allDependencies else "None"

    def get_project(self): #same as above functions for to get repository URLs
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT p.RepoURL 
                FROM Projects p
                JOIN Teams t ON p.teamID = t.teamID
                WHERE t.teamID = %s""", [self.teamID])
            row = cursor.fetchone()
            return row[0] if row else "No repository assigned"
    
    def get_department(self): #same as above functions to get department names
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT d.departmentName 
                FROM Department d
                JOIN Teams t ON d.departmentID = t.departmentID
                WHERE t.teamID = %s""", [self.teamID])
            row = cursor.fetchone()
            return row[0] if row else "No department assigned"
    
    def get_members(self): #same as above functions to get team members names for a specific team
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT u.firstName || " " || u.lastName 
                FROM User u
                JOIN Engineer e ON u.userID = e.userID
                JOIN Engineer_Alloc ea on e.engineerID = ea.engineerID
                WHERE ea.teamID = %s""", [self.teamID])
            rows = cursor.fetchall()
            return ", ".join([row[0] for row in rows]) if rows else "No members assigned"
    
    def get_channels(self): #same as above functions to get any extra communication channels the team has
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT DISTINCT c.channelName 
                FROM Channels c
                JOIN Teams t ON c.teamID = t.teamID
                WHERE t.teamID = %s""", [self.teamID])
            rows = cursor.fetchall()
            return ", ".join([row[0] for row in rows]) if rows else "No communication channels assigned"
    
    def get_focuses(self):
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT DISTINCT d.focusAreaName 
                FROM Development_Focus_Area d
                JOIN Teams t ON d.teamID = t.teamID
                WHERE t.teamID = %s""", [self.teamID])
            rows = cursor.fetchall()
            return ", ".join([row[0] for row in rows]) if rows else "No focus areas assigned"