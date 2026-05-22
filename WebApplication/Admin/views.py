#AUTHOR:Jack Connolly

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.db import connection, transaction
from django.contrib import messages
from django.utils import timezone
from Teams.models import Team
from datetime import date
from Audit.models import Audit
from get_user import get_user

@user_passes_test(lambda u: u.is_staff or u.is_superuser, login_url='dashboard') #Ensure only admins or staff can access add teams
def add_teams(request):
    if request.method == 'POST': #If a POST request is sent from the page
        teamName = request.POST.get('teamName') #get elements for created team from the form
        departmentID = request.POST.get('department')
        managerID = request.POST.get('manager')
        email = request.POST.get('contactEmail')
        status = request.POST.get('teamStatus')
        description = request.POST.get('teamDescription')
        projectID = request.POST.get('project')
        member_ids = request.POST.getlist('members') #get the list of members from the form
        today = timezone.now().strftime('%Y-%m-%d') #create string to hold the current date
        try: 
            with transaction.atomic(): #ensure database integrity by ensuring only correct teams are saved 
                with connection.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO Teams (teamName, departmentID, managerID, contactEmail, teamStatus, teamDescription, teamCreationDate)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)""", [teamName, departmentID, managerID, email, status, description, today]) #insert into teams table the new team created with the fields filled              
                    newTeamID = cursor.lastrowid #get the ID for the team just created so we can easily link in other tables
                    
                    if projectID != "None":
                        cursor.execute("UPDATE Projects SET teamID = %s WHERE projectID = %s", [newTeamID, projectID]) #ensure projects is only updated if the team was given a projectURL

                    for engID in member_ids: #for each engineer in the new team
                        cursor.execute("INSERT INTO Engineer_Alloc (engineerID, teamID, dateAssigned) VALUES (%s, %s, %s)", [engID, newTeamID, today]) #update engineer allocation with the members assigned to the team
                        
                        cursor.execute("UPDATE Engineer SET teamID = %s WHERE engineerID = %s", [newTeamID, engID]) #update the teamID for engineers that were assigned to a new team
            messages.success(request, f"Team {teamName} created successfully") #post a message that the user can see to indicate successful team creation
            currentUser = get_user()
            Audit.objects.create(
                    entityType="Team",
                    entityID=str(newTeamID),
                    actionID="INSERT",
                    changedBy=currentUser if currentUser else 56
                )
            return redirect('teams_management') #redirects the user to the teams management page so they can see the team created
        except Exception as e: #in case of an error when creating a team
            messages.error(request, f"Error: {e}") #displays the error that actually happened e.g teamName is null

    with connection.cursor() as cursor: #if the request is a GET request
        cursor.execute("SELECT departmentID, departmentName FROM Department") #select all of the departmentIDs, departmentNames from the Department table
        departments = [{'departmentID': r[0], 'departmentName': r[1]} for r in cursor.fetchall()] #create a table containing all the details of the departments taken

        cursor.execute("SELECT projectID, repoURL FROM Projects WHERE repoURL IS NOT NULL") #get all the projectIDs and repoURLs from the Projects table where the team has a projectURL that isnt null
        repositories = [{'id': r[0], 'url': r[1]} for r in cursor.fetchall()] #create table repositories containing all the details of the projects taken

        cursor.execute("""
            SELECT e.engineerID, u.firstName || ' ' || u.lastName 
            FROM Engineer e 
            JOIN User u ON e.userID = u.userID
            ORDER BY u.firstName""")
        engineers = [{'id': r[0], 'name': r[1]} for r in cursor.fetchall()] #SQL to select all the engineers and get their first and last name from the Users table
    context = {
        'departments': departments,
        'repositories': repositories,
        'engineers': engineers, #context so the addTeams.html can understand what each term is
    }
    return render(request, 'Admin/addTeams.html', context) #render the addTeams.html page with the context fetched from other tables in the database

@user_passes_test(lambda u: u.is_staff or u.is_superuser, login_url='dashboard') #Check if user is a staff member or admin
def teams_management(request):
    teams = Team.objects.all().order_by('teamName') #Get all objects from the team model and order them by team name
    return render(request, 'Admin/teamsManagement.html', {'teams': teams}) #render the teamsMangement.html page and give it the context fetched from the Team model

@user_passes_test(lambda u: u.is_superuser, login_url='dashboard') #Only let users access this page if they are an admin
def user_permissions(request):
    if request.method == 'POST': #if post request is sent from the page
        userID = request.POST.get('userID') #get the selected users userID
        userToEdit = User.objects.get(id=userID) #get the specific user from the User model based on their userID
        if userToEdit == request.user and not request.user.is_superuser:
            messages.error(request, "You cannot change your own permissions.") #ensure staff members cannot give themselves superuser
        else:
            userToEdit.is_staff = 'is_staff' in request.POST #change selected user to staff in auth_user
            userToEdit.is_superuser = 'is_superuser' in request.POST #change selected user to superuser in auth_user
            userToEdit.is_active = 'is_active' in request.POST #change selected user to be active in auth_user
            userToEdit.save() #save the changes made to the user
            messages.success(request, f"Permissions updated successfully for user {userToEdit.username}") #send a message saying the permissions were updated successfully
            currentUser = get_user()
            Audit.objects.create(
                entityType="User",
                entityID=str(userID),
                actionID="UPDATE",
                changedBy=currentUser if currentUser else 56
            )
    allUsers = User.objects.all().order_by('username') #by default get all the users from the User model
    return render(request, 'Admin/userPermissions.html', {'allUsers': allUsers}) #render the userPermissions.html page with allUsers fetched from the User model

@user_passes_test(lambda u: u.is_staff or u.is_superuser, login_url='dashboard') #check if user is a superuser or staff
def edit_team(request, teamID): #pass the teamID as a parameter to enable prefilling for more effective use
    if request.method == 'POST': #if a POST request is sent from the page
        teamName = request.POST.get('teamName') #get all fields from the form that was filled
        departmentID = request.POST.get('department')
        managerID = request.POST.get('manager')
        email = request.POST.get('contactEmail')
        status = request.POST.get('teamStatus')
        description = request.POST.get('teamDescription')
        projectID = request.POST.get('project')
        member_ids = request.POST.getlist('members')
        try:
            with transaction.atomic(): #ensure database integrity with atomic transactions to ensure only valid teams are made
                with connection.cursor() as cursor:
                    if status == "Disbanded": #check if the team status was changed to disbanded
                        cursor.execute("UPDATE Projects SET teamID = NULL WHERE teamID = %s", [teamID]) #set any projects belonging to the team teamID to NULL
                        cursor.execute("UPDATE Engineer SET teamID = NULL WHERE teamID = %s", [teamID]) #set any engineers team to NULL who were in the team
                        cursor.execute("DELETE FROM Engineer_Alloc WHERE teamID = %s", [teamID]) #delete any engineer allocations for the team
                        cursor.execute("DELETE FROM Teams WHERE teamID = %s", [teamID]) #delete the team from Teams
                        messages.success(request, f"Team '{teamName}' has been disbanded and removed.") #display a message showing the team has been deleted
                        return redirect('teams_management') #redirect the user back the teams management page
                    else:
                        cursor.execute("""
                            UPDATE Teams 
                            SET teamName=%s, departmentID=%s, managerID=%s, contactEmail=%s, 
                                teamStatus=%s, teamDescription=%s
                            WHERE teamID=%s""", [teamName, departmentID, managerID, email, status, description, teamID]) #Update the Teams table with the new details from the edit team form
                        
                        if projectID == "None":
                            cursor.execute("UPDATE Projects SET teamID = NULL WHERE teamID = %s", [teamID]) #If no projectURL then set the Project to NULL
                        else:
                            cursor.execute("UPDATE Projects SET teamID = %s WHERE projectID = %s", [teamID, projectID]) #If the projectID is not null then update the Projects to the relevant teamID
                        
                        cursor.execute("DELETE FROM Engineer_Alloc WHERE teamID = %s", [teamID]) #delete all engineer allocations for any teams being added to the team
                        
                        for engID in member_ids:
                            cursor.execute("INSERT INTO Engineer_Alloc (engineerID, teamID, dateAssigned) VALUES (%s, %s, %s)", [engID, teamID, date.today()]) #for each engineer in the team create a new engineer allocation

                        userID = get_user()
                        Audit.objects.create(
                            entityType="Team",
                            entityID=str(teamID),
                            actionID="UPDATE",
                            changedBy=userID if userID else 56
                        )
                messages.success(request, f"Changes saved for {teamName}") #Create message saying changes saved for the created team
                return redirect('teams_management') #redirect the user back to the teams management page after making changes
        
        except Exception as e: #in case of an error when editing a team
            messages.error(request, f"Error updating team: {e}") #display details about the error to the user
            
    
    with connection.cursor() as cursor: #for a GET request
        cursor.execute("SELECT teamName, departmentID, managerID, contactEmail, teamStatus, teamDescription FROM Teams WHERE teamID = %s", [teamID]) #get the details for Teams
        row = cursor.fetchone()
        team_data = {
            'teamName': row[0], 'departmentID': row[1], 'managerID': row[2],
            'contactEmail': row[3], 'teamStatus': row[4], 'teamDescription': row[5] #Create tables for the teams fetched from the Teams table
        }

        cursor.execute("SELECT projectID FROM Projects WHERE teamID = %s", [teamID]) #select projectIDs from the Projects table where the teamID matches
        projRow = cursor.fetchone()
        currentProjectID = projRow[0] if projRow else None #get the projectID for the current team
        
        cursor.execute("""
            SELECT e.engineerID, u.firstName || ' ' || u.lastName 
            FROM Engineer e JOIN User u ON e.userID = u.userID
            WHERE e.engineerID IN (SELECT engineerID FROM Engineer_Alloc WHERE teamID = %s)""", [teamID]) #Get all the engineers in the current team
        currentMembers = [{'id': r[0], 'name': r[1]} for r in cursor.fetchall()] #create table containing all members of the current team
        
        cursor.execute("SELECT departmentID, departmentName FROM Department") #get all the details for Departments and create a table for dropdown options
        departments = [{'id': r[0], 'name': r[1]} for r in cursor.fetchall()]
        
        cursor.execute("SELECT projectID, repoURL FROM Projects WHERE repoURL IS NOT NULL")  #get all details for projects for dropdown options
        repositories = [{'id': r[0], 'url': r[1]} for r in cursor.fetchall()]

        cursor.execute("""
            SELECT e.engineerID, u.userID, u.firstName || ' ' || u.lastName 
            FROM Engineer e JOIN User u ON e.userID = u.userID""")
        engineers = [{'id': r[0], 'userID': r[1], 'name': r[2]} for r in cursor.fetchall()] # get all the available users in the database for dropdown menu
        
    context = {
        'team': team_data,
        'currentProjectID': currentProjectID,
        'currentMembers': currentMembers,
        'departments': departments,
        'repositories': repositories,
        'engineers': engineers, #create context so it can be passed to the editTeam.html
    }
    return render(request, 'Admin/editTeam.html', context) #render the editTeam page
