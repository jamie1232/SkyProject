# AUTHOR:Jamie Buttigieg
from django.shortcuts import render # Import the render function to render templates with context data
from django.contrib.auth.decorators import login_required
from django.db import connection
import json

@login_required
def datavisualisation(request):
    # Initialize lists to hold data for charts
    teamlabels = []         # List to hold team names for the team projects chart
    teamcounts = []         # List to hold project counts for each team for the team projects chart
    departmentlabels = []   
    departmentcounts = []   
    meetinglabels = []      
    meetingcounts = []      
    employeelabels = []     
    employeecounts = []     

    with connection.cursor() as cursor:
        # Query to get top 8 teams by number of projects
        cursor.execute("""
            SELECT teamName, numProjects
            FROM Teams
            ORDER BY numProjects DESC
            LIMIT 8
        """)
        rows = cursor.fetchall() 
        teamlabels = [row[0] for row in rows] #
        teamcounts = [row[1] if row[1] is not None else 0 for row in rows]

        # Query to get departments and count of teams in each
        cursor.execute("""
            SELECT d.departmentName, COUNT(t.teamID)
            FROM Department d
            LEFT JOIN Teams t ON d.departmentID = t.departmentID
            GROUP BY d.departmentID, d.departmentName
            ORDER BY COUNT(t.teamID) DESC
        """)
        rows = cursor.fetchall()
        departmentlabels = [row[0] for row in rows]
        departmentcounts = [row[1] for row in rows]

        # Query to get meeting platforms and their counts
        cursor.execute("""
            SELECT platform, COUNT(*)
            FROM Schedule_meeting
            GROUP BY platform
            ORDER BY COUNT(*) DESC
        """)
        rows = cursor.fetchall()
        meetinglabels = [row[0] if row[0] else "Unknown" for row in rows]
        meetingcounts = [row[1] for row in rows]
        print("MEETING LABELS:", meetinglabels) # Print the meeting labels to the console for debugging
        print("MEETING COUNTS:", meetingcounts)

    # Prepare context dictionary with JSON-encoded data for the template
    context = {
        'teamlabels': json.dumps(teamlabels),
        'teamcounts': json.dumps(teamcounts),
        'departmentlabels': json.dumps(departmentlabels),
        'departmentcounts': json.dumps(departmentcounts),
        'meetinglabels': json.dumps(meetinglabels),
        'meetingcounts': json.dumps(meetingcounts),
        'employeelabels': json.dumps(employeelabels),
        'employeecounts': json.dumps(employeecounts),
    }

    # Render the data visualization template
    return render(request, 'DataVis/data_vis.html', context)
