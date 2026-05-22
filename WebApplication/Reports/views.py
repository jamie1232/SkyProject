from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import HttpResponse
from django.shortcuts import render
from Teams.models import Team


def get_teams_without_managers():
    """
    Returns teams where:
    - managerID is NULL
    - managerID is 0
    - managerID points to a user who does not exist
    """
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT t.teamID
            FROM Teams t
            LEFT JOIN User u ON u.userID = t.managerID
            WHERE t.managerID IS NULL OR t.managerID = 0 OR u.userID IS NULL
        """)
        team_ids = [row[0] for row in cursor.fetchall()]

    return Team.objects.filter(teamID__in=team_ids).order_by("teamName")


def build_summary_rows():
    """
    Builds the summary report using helper methods already inside Teams/models.py.
    """
    rows = []
    teams = Team.objects.all().order_by("teamName")

    for team in teams:
        rows.append({
            "team_id": team.teamID,
            "team_name": team.teamName,
            "status": team.status,
            "department": team.get_department(),
            "manager": team.get_manager(),
            "contact": team.contact or "No contact listed",
            "members": team.get_members(),
            "skills": team.get_skills(),
            "dependencies": team.get_dependencies(),
            "repository": team.get_project(),
        })

    return rows


@login_required
def reports_index(request):
    teams = Team.objects.all().order_by("teamName")
    active_teams = Team.objects.filter(status="Active").count()
    inactive_teams = teams.count() - active_teams
    teams_without_managers = get_teams_without_managers()
    summary_rows = build_summary_rows()

    context = {
        "total_teams": teams.count(),
        "active_teams": active_teams,
        "inactive_teams": inactive_teams,
        "teams_without_managers": teams_without_managers,
        "summary_rows": summary_rows,
    }

    return render(request, "Reports/reports.html", context)


@login_required
def export_reports_excel(request):
    try:
        from openpyxl import Workbook
        from openpyxl.utils import get_column_letter
    except ImportError:
        return HttpResponse(
            "openpyxl is not installed. Run: pip install openpyxl",
            status=500,
            content_type="text/plain",
        )

    summary_rows = build_summary_rows()
    teams_without_managers = get_teams_without_managers()

    workbook = Workbook()

    summary_sheet = workbook.active
    summary_sheet.title = "Summary Report"

    summary_sheet.append([
        "Team ID",
        "Team Name",
        "Status",
        "Department",
        "Manager",
        "Contact",
        "Members",
        "Skills",
        "Dependencies",
        "Repository",
    ])

    for row in summary_rows:
        summary_sheet.append([
            row["team_id"],
            row["team_name"],
            row["status"],
            row["department"],
            row["manager"],
            row["contact"],
            row["members"],
            row["skills"],
            row["dependencies"],
            row["repository"],
        ])

    no_manager_sheet = workbook.create_sheet("Teams Without Managers")
    no_manager_sheet.append(["Team ID", "Team Name", "Status", "Contact"])

    for team in teams_without_managers:
        no_manager_sheet.append([
            team.teamID,
            team.teamName,
            team.status,
            team.contact or "No contact listed",
        ])

    totals_sheet = workbook.create_sheet("Team Counts")
    totals_sheet.append(["Metric", "Value"])
    totals_sheet.append(["Total teams", Team.objects.count()])
    totals_sheet.append(["Active teams", Team.objects.filter(status="Active").count()])
    totals_sheet.append(["Teams without managers", teams_without_managers.count()])

    for sheet in workbook.worksheets:
        for column_cells in sheet.columns:
            column_letter = get_column_letter(column_cells[0].column)
            max_length = max(
                len(str(cell.value)) if cell.value is not None else 0
                for cell in column_cells
            )
            sheet.column_dimensions[column_letter].width = min(max_length + 2, 45)

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="sky_engineering_reports.xlsx"'

    workbook.save(response)
    return response


@login_required
def export_reports_pdf(request):
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import landscape, A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    except ImportError:
        return HttpResponse(
            "reportlab is not installed. Run: pip install reportlab",
            status=500,
            content_type="text/plain",
        )

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="sky_engineering_reports.pdf"'

    document = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=24,
        leftMargin=24,
        topMargin=24,
        bottomMargin=24,
    )

    styles = getSampleStyleSheet()
    elements = []

    teams_without_managers = get_teams_without_managers()
    summary_rows = build_summary_rows()

    elements.append(Paragraph("Sky Engineering Reports", styles["Title"]))
    elements.append(Spacer(1, 12))

    counts_table = Table([
        ["Metric", "Value"],
        ["Total teams", Team.objects.count()],
        ["Active teams", Team.objects.filter(status="Active").count()],
        ["Teams without managers", teams_without_managers.count()],
    ])

    counts_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(counts_table)
    elements.append(Spacer(1, 18))

    elements.append(Paragraph("Teams Without Managers", styles["Heading2"]))

    no_manager_data = [["Team ID", "Team Name", "Status", "Contact"]]

    for team in teams_without_managers:
        no_manager_data.append([
            team.teamID,
            team.teamName,
            team.status,
            team.contact or "No contact listed",
        ])

    if len(no_manager_data) == 1:
        no_manager_data.append(["-", "No teams without managers", "-", "-"])

    no_manager_table = Table(no_manager_data, repeatRows=1)

    no_manager_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))

    elements.append(no_manager_table)
    elements.append(Spacer(1, 18))

    elements.append(Paragraph("Summary Report", styles["Heading2"]))

    summary_data = [["Team", "Department", "Manager", "Status", "Contact"]]

    for row in summary_rows:
        summary_data.append([
            row["team_name"],
            row["department"],
            row["manager"],
            row["status"],
            row["contact"],
        ])

    summary_table = Table(summary_data, repeatRows=1)

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))

    elements.append(summary_table)

    document.build(elements)
    return response
