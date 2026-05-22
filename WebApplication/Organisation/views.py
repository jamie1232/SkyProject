from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import connection
from .models import Department
from Teams.models import Team


@login_required
def departments_index(request):
    """Searchable list of all departments."""
    query = request.GET.get('q', '').strip()
    if query:
        departments = Department.objects.filter(
            department_name__icontains=query
        )
    else:
        departments = Department.objects.all()

    context = {
        'departments': departments,
        'query': query,
    }
    return render(request, 'Organisation/departments.html', context)


@login_required
def department_detail(request, pk):
    """One department's head, description, and teams."""
    department = get_object_or_404(Department, department_id=pk)
    teams = Team.objects.all().filter(departmentID=pk).order_by('teamName')
    head_name = department.get_head_name()
    context = {
        'department': department,
        'teams': teams,
        'head_name': head_name,
    }
    return render(request, 'Organisation/department_detail.html', context)


@login_required
def organisation_index(request):
    """
    Whole organisation overview: every department, all teams, and
    the dependencies between teams (the 'how teams are related' view).
    """
    departments = Department.objects.all()

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT t.teamName, t.departmentID, td.dependencyType
            FROM Team_Dependency td
            JOIN Teams t ON td.teamID = t.teamID
            WHERE t.teamStatus = 'Active'
            ORDER BY t.departmentID, t.teamName
        """)
        all_dependencies = cursor.fetchall()

    context = {
        'departments': departments,
        'all_dependencies': all_dependencies,
    }
    return render(request, 'Organisation/organisation.html', context)
