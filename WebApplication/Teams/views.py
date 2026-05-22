#AUTHOR:Jack Connolly

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Team
from django.db.models import Q #Allows or logic in queries
from django.db import connection
from django.db.models.functions import Lower

def teams_index(request):
    teamSearch = request.GET.get("q", "").strip() #check if there is a search for a team, manager, or department
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"
    
    if not is_ajax and not request.user.is_authenticated:
        return redirect('login')
    if teamSearch: #if there is a search then
        manager_ids = []
        department_ids = [] #create lists to contain the manager and department ids that match the search
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT userID FROM User 
                WHERE firstName LIKE %s OR lastName LIKE %s""", [f"%{teamSearch}%", f"%{teamSearch}%"])
            manager_ids = [row[0] for row in cursor.fetchall()] #SQL to get the user ids for managers that match the search and add them to the list
            cursor.execute("""
                SELECT departmentID FROM Department 
                WHERE departmentName LIKE %s""", [f"%{teamSearch}%"])
            department_ids = [row[0] for row in cursor.fetchall()] #SQL to get the department names that match the search and add their ids to the list
        teams = Team.objects.filter(
            Q(teamName__icontains=teamSearch) | 
            Q(managerID__in=manager_ids) | 
            Q(departmentID__in=department_ids), 
            status="Active").order_by("teamName") #filter teams based on whether the search matches a team name, manager name or department name and the team is active
    else:
        teams = Team.objects.filter(status="Active").order_by(Lower("teamName")) #if no search query then return all the active teams
    context = {"teams": teams, "teamSearch": teamSearch}
    if is_ajax:
        return render(request, "Teams/team_results.html", context) #if request is an AJAX request then return the results from the search as a partial template to update the page without a full reload
    return render(request, "Teams/teams.html", context)